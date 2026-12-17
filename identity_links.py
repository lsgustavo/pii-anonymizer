import re
import unicodedata
from dataclasses import dataclass, field
from secrets import token_hex

from protection import ProtectionError


PRIMARY_ROLES = {
    "resident", "owner", "tenant", "patient", "recipient", "visitor",
    "contractor", "reporter", "complainant", "host",
}
NAME_TYPES = {"PERSON", "PROPERTY_PERSON", "LABELED_PERSON"}
EMAIL_TYPES = {"EMAIL_ADDRESS", "OBFUSCATED_EMAIL"}


class AmbiguousIdentity(ProtectionError):
    pass


def name_key(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def email_key(value):
    value = re.sub(r"\[dot\]|\(dot\)|\bdot\b", ".", value, flags=re.IGNORECASE)
    value = re.sub(r"\[at\]|\(at\)|\bat\b", "@", value, flags=re.IGNORECASE)
    return re.sub(r"\s+", "", value).casefold()


def email_local_part(name):
    value = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    words = [word for word in re.findall(r"[a-z0-9]+", value) if word not in {"mr", "mrs", "ms", "dr", "sir"}]
    local = ".".join(words)[:48].strip(".")
    if not local:
        raise AmbiguousIdentity("Generated name cannot form an email identity")
    return local


@dataclass
class IdentityBlock:
    start: int
    end: int
    name_start: int
    name_end: int
    role: str
    source_name: str = field(repr=False)
    explicit_id: tuple | None = field(default=None, repr=False)
    units: frozenset = field(default_factory=frozenset, repr=False)
    identity: tuple | None = field(default=None, repr=False)


class IdentityLinks:
    def __init__(self, text, results):
        self.text = text
        self.results = results
        self.blocks = self.find_blocks()
        self.name_identities = {}
        self.email_owners = {}
        self.profiles = {}
        self.profile_emails = {}
        self.used_emails = set()
        self.assign_identities()
        self.link_emails()

    def find_blocks(self):
        anchors = {}
        for result in self.results:
            if result.entity_type not in {"PROPERTY_PERSON", "LABELED_PERSON"}:
                continue
            source = self.text[result.start:result.end]
            match = re.fullmatch(r"([A-Za-z]+)\s*:\s*(\S(?:.*\S)?)", source)
            if match and match[1].casefold() in PRIMARY_ROLES:
                anchors[result.start] = (
                    result.end, result.start + match.start(2), match[1].casefold(), match[2]
                )
        blocks = []
        positions = sorted(anchors)
        for index, start in enumerate(positions):
            name_end, name_start, role, source_name = anchors[start]
            end = positions[index + 1] if index + 1 < len(positions) else len(self.text)
            gap = re.search(r"\n[ \t]*\n", self.text[name_end:end])
            if gap:
                end = name_end + gap.start()
            body = self.text[name_end:end]
            if re.match(r"[ \t]*(?:(?:and|or)\b|[&/])[ \t]*\S", body, re.IGNORECASE):
                raise AmbiguousIdentity("A person field contains an unresolved joint declaration")
            ids = {
                (match[1].casefold(), match[2].casefold())
                for match in re.finditer(
                    r"\b(resident|owner|tenant|patient|recipient|visitor|contractor|reporter|complainant|host)\s+id\s*[:#=]\s*([A-Za-z0-9][A-Za-z0-9._/-]{0,63})\b",
                    body, re.IGNORECASE,
                )
            }
            if len(ids) > 1:
                raise AmbiguousIdentity("Conflicting identity identifiers")
            if ids and next(iter(ids))[0] != role:
                raise AmbiguousIdentity("Identifier role does not match the declared person")
            units = frozenset(
                match[1].casefold()
                for match in re.finditer(
                    r"\b(?:unit|apartment|apt\.?|suite)\s*[:#=]?\s*([A-Za-z]{0,3}[-/]?\d{1,5}[A-Za-z]?)\b",
                    body, re.IGNORECASE,
                )
            )
            blocks.append(IdentityBlock(
                start, end, name_start, name_end, role, source_name,
                next(iter(ids)) if ids else None, units,
            ))
        return blocks

    def assign_identities(self):
        names_for_id = {}
        peers_by_name = {}
        for block in self.blocks:
            key = name_key(block.source_name)
            peers_by_name.setdefault(key, []).append(block)
            if block.explicit_id:
                names_for_id.setdefault(block.explicit_id, set()).add(key)
        if any(len(names) > 1 for names in names_for_id.values()):
            raise AmbiguousIdentity("One identifier has conflicting names")
        context = {
            key: (
                {peer.explicit_id for peer in peers if peer.explicit_id},
                set().union(*(peer.units for peer in peers)),
                len(peers),
            )
            for key, peers in peers_by_name.items()
        }
        for block in self.blocks:
            key = name_key(block.source_name)
            ids, units, peer_count = context[key]
            if block.explicit_id:
                identity = ("id",) + block.explicit_id
            elif len(ids) == 1 and len(units) <= 1:
                identity = ("id",) + next(iter(ids))
            elif ids or (peer_count > 1 and len(units) > 1):
                raise AmbiguousIdentity("Repeated name lacks an unambiguous identity")
            else:
                identity = ("local_name", key)
            block.identity = identity
            self.name_identities.setdefault(key, set()).add(identity)

    def block_at(self, start, end):
        return next((block for block in self.blocks if block.start <= start and end <= block.end), None)

    def has_other_people(self, block):
        for result in self.results:
            if result.entity_type not in NAME_TYPES:
                continue
            if result.start == block.start and result.end == block.name_end:
                continue
            if not (block.start <= result.start < block.end):
                continue
            if block.name_start <= result.start and result.end <= block.name_end:
                continue
            if result.entity_type == "PERSON" and any(
                field.entity_type == "PROPERTY_IDENTIFIER"
                and field.start <= result.start and result.end <= field.end
                for field in self.results
            ):
                continue
            if result.entity_type != "PERSON" or name_key(self.text[result.start:result.end]) != name_key(block.source_name):
                return True
        return False

    def link_emails(self):
        emails = [result for result in self.results if result.entity_type in EMAIL_TYPES]
        for result in emails:
            block = self.block_at(result.start, result.end)
            if block is None or self.has_other_people(block):
                raise AmbiguousIdentity("Email ownership is not explicit")
            index = self.blocks.index(block)
            if index:
                previous = self.blocks[index - 1]
                same_paragraph = not re.search(r"\n[ \t]*\n", self.text[previous.name_end:block.start])
                previous_emails = any(previous.start <= email.start < previous.end for email in emails)
                if same_paragraph and previous.identity != block.identity and (
                    previous.role != block.role or not previous_emails
                ):
                    raise AmbiguousIdentity("Several people precede an unresolved email")
            source = email_key(self.text[result.start:result.end])
            owner = self.email_owners.setdefault(source, block.identity)
            if owner != block.identity:
                raise AmbiguousIdentity("An email is associated with different identities")

    def person_identity(self, start, end, source):
        block = self.block_at(start, end)
        if block and block.name_start <= start and end <= block.name_end:
            return block.identity
        identities = self.name_identities.get(name_key(source), set())
        if len(identities) > 1:
            raise AmbiguousIdentity("An unqualified name has multiple possible identities")
        return next(iter(identities)) if identities else None

    def person(self, session, start, end, source):
        identity = self.person_identity(start, end, source)
        if identity is None:
            return session.replace("PERSON", source)
        if identity not in self.profiles:
            self.profiles[identity] = session.replace("PERSON", source, identity=identity)
        session.originals.add(source)
        return self.profiles[identity]

    def email(self, session, source):
        identity = self.email_owners.get(email_key(source))
        if identity is None:
            raise AmbiguousIdentity("Email has no resolved identity")
        if identity not in self.profiles:
            block = next(block for block in self.blocks if block.identity == identity)
            self.profiles[identity] = session.replace("PERSON", block.source_name, identity=identity)
        if identity not in self.profile_emails:
            local = email_local_part(self.profiles[identity])
            for attempt in range(100):
                candidate = f"{local}{'.' + token_hex(4) if attempt else ''}@example.com"
                if candidate not in self.used_emails:
                    self.used_emails.add(candidate)
                    self.profile_emails[identity] = candidate
                    break
            else:
                raise ProtectionError("Email replacement space exhausted")
        session.originals.add(source)
        return self.profile_emails[identity]
