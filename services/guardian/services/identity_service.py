from models.identity import Identity
from models.role import Role
from models.permission import Permission
from repositories.identity_repository import IdentityRepository

class IdentityService:
    def __init__(self, repository: IdentityRepository):
        self.repository = repository

    def get_identity(self, identity_id: str) -> Identity | None:
        return self.repository.get_identity(identity_id)

    def get_active_identity(self, identity_id: str) -> Identity | None:
        identity = self.get_identity(identity_id)

        if identity is None:
            return None

        if not identity.is_active():
            return None

        return identity

    def get_identity_roles(self, identity_id: str) -> tuple[Role, ...]:
        identity = self.get_active_identity(identity_id)

        if identity is None:
            return ()

        roles: list[Role] = []

        for role_id in sorted(identity.role_ids):
            role = self.repository.get_role(role_id)

            if role is None or not role.enabled:
                return ()

            if (
                identity.identity_type
                not in role.allowed_identity_types
            ):
                return ()

            roles.append(role)

        return tuple(roles)

    def get_identity_permissions(self, identity_id: str) -> tuple[Permission, ...]:
        permissions: dict[str, Permission] = {}

        for role in self.get_identity_roles(identity_id):
            for permission_id in sorted(role.permission_ids):
                permission = self.repository.get_permission(permission_id)

                if permission is None:
                    return ()

                if permission.enabled:
                    permissions[permission_id] = permission

        return tuple(permissions.values())

identity_repository = IdentityRepository()

identity_service = IdentityService(repository = identity_repository)