from threading import RLock
from uuid import UUID
from models.identity import Identity, IdentityStatus
from models.role import Role
from models.permission import Permission
from models.credential import Credential

class IdentityRepository:
    def __init__(self):
        self._identities: dict[str, Identity] = {}
        self._roles: dict[str, Role] = {}
        self._permissions: dict[str, Permission] = {}
        self._credentials: dict[UUID, Credential] = {}
        self._lock = RLock()

    def add_identity(self, identity: Identity) -> Identity:
        with self._lock:
            if identity.identity_id in self._identities:
                raise ValueError("Identity already exists.")

            for role_id in identity.role_ids:
                role = self._roles.get(role_id)

                if role is None or not role.enabled:
                    raise ValueError("Identity references an unavailable role.")

                if (
                    identity.identity_type
                    not in role.allowed_identity_types
                ):
                    raise ValueError("Role is incompatible with identity type.")

            self._identities[identity.identity_id] = identity

            return identity

    def get_identity(self, identity_id: str) -> Identity | None:
        with self._lock:
            return self._identities.get(identity_id)

    def list_identities(self) -> tuple[Identity, ...]:
        with self._lock:
            return tuple(self._identities.values())

    def add_role(self, role: Role) -> Role:
        with self._lock:
            if role.role_id in self._roles:
                raise ValueError("Role already exists.")

            if not role.permission_ids.issubset(self._permissions.keys()):
                raise ValueError("Role references unknown permissions.")

            self._roles[role.role_id] = role

            return role

    def get_role(self, role_id: str) -> Role | None:
        with self._lock:
            return self._roles.get(role_id)

    def list_roles(self) -> tuple[Role, ...]:
        with self._lock:
            return tuple(self._roles.values())

    def add_permission(self, permission: Permission) -> Permission:
        with self._lock:
            if (
                permission.permission_id
                in self._permissions
            ):
                raise ValueError("Permission already exists.")

            self._permissions[permission.permission_id] = permission

            return permission

    def get_permission(self, permission_id: str) -> Permission | None:
        with self._lock:
            return self._permissions.get(permission_id)

    def list_permissions(self) -> tuple[Permission, ...]:
        with self._lock:
            return tuple(self._permissions.values())

    def add_credential(self, credential: Credential) -> Credential:
        with self._lock:
            if (
                credential.credential_id
                in self._credentials
            ):
                raise ValueError("Credential already exists.")

            identity = self._identities.get(credential.identity_id)

            if identity is None or not identity.is_active():
                raise ValueError("Credentials requires an active identity.")

            if (
                identity.expires_at is not None
                and credential.expires_at
                > identity.expires_at
            ):
                raise ValueError("Credential cannot outlive its identity.")

            self._credentials[credential.credential_id] = credential

            return credential

    def get_credential(self, credential_id: UUID) -> Credential | None:
        with self._lock:
            return self._credentials.get(credential_id)

    def set_identity_status(self, identity_id: str, status: IdentityStatus):
        with self._lock:
            identity = self._identities.get(identity_id)

            if identity is None:
                raise ValueError("Identity does not exist.")

            if (
                identity.status == IdentityStatus.REVOKED
                and status != IdentityStatus.REVOKED
            ):
                raise ValueError("Revoked identities cannot be reactivated.")

            updated = identity.model_copy(update = { "status": status })

            self._identities[identity_id] = updated

            return updated