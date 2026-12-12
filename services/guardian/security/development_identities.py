from datetime import datetime, timedelta, timezone
from models.identity import Identity, IdentityType
from models.role import Role
from models.permission import Permission, PermissionEffect
from models.action import ActionOrigin
from models.capability import Capability
from repositories.identity_repository import IdentityRepository

def provision_development_identities(repository: IdentityRepository):
    permissions = [
        Permission(
            permission_id = "permission.lighting.on",
            name = "Turn On Household Lights",
            capability = Capability.LIGHT_TURN_ON,
            target_ids = frozenset({
                "light.living_room",
                "light.bedroom",
                "light.kitchen",
            }),
            allowed_origins = frozenset({
                ActionOrigin.DASHBOARD,
                ActionOrigin.MOBILE
            }),
            effect = PermissionEffect.ALLOW
        ),

        Permission(
            permission_id="permission.guest.lighting",
            name="Guest Living Room Lighting",
            capability=Capability.LIGHT_TURN_ON,
            target_ids=frozenset({
                "light.living_room",
            }),
            allowed_origins=frozenset({
                ActionOrigin.DASHBOARD,
            }),
            effect=PermissionEffect.ALLOW,
        ),

        Permission(
            permission_id="permission.ai.lighting",
            name="Intelligence Lighting Control",
            capability=Capability.LIGHT_TURN_ON,
            target_ids=frozenset({
                "light.living_room",
            }),
            allowed_origins=frozenset({
                ActionOrigin.INTELLIGENCE,
            }),
            effect=PermissionEffect.ALLOW,
        ),

        Permission(
            permission_id="permission.presence.announce",
            name="Household Arrival Announcements",
            capability=Capability.ANNOUNCEMENT_SPEAK,
            target_ids=frozenset({
                "media_player.hallway",
            }),
            allowed_origins=frozenset({
                ActionOrigin.AUTOMATION,
            }),
            effect=PermissionEffect.ALLOW,
        ),

        Permission(
            permission_id="permission.owner.unlock",
            name="Owner Front Door Access",
            capability=Capability.LOCK_UNLOCK,
            target_ids=frozenset({
                "lock.front_door",
            }),
            allowed_origins=frozenset({
                ActionOrigin.DASHBOARD,
                ActionOrigin.MOBILE,
            }),
            effect=PermissionEffect.ALLOW,
        ),
    ]

    for permission in permissions:
        repository.add_permission(permission)

    roles = [
        Role(
            role_id="role.household_owner",
            name="Household Owner",
            description="Development household owner.",
            allowed_identity_types=frozenset({
                IdentityType.OCCUPANT,
            }),
            permission_ids=frozenset({
                "permission.lighting.on",
                "permission.owner.unlock",
            }),
        ),

        Role(
            role_id="role.household_guest",
            name="Household Guest",
            description="Restricted temporary guest.",
            allowed_identity_types=frozenset({
                IdentityType.GUEST,
            }),
            permission_ids=frozenset({
                "permission.guest.lighting",
            }),
        ),

        Role(
            role_id="role.intelligence",
            name="Intelligence Service",
            description="Restricted AI service identity.",
            allowed_identity_types=frozenset({
                IdentityType.SERVICE,
            }),
            permission_ids=frozenset({
                "permission.ai.lighting",
            }),
        ),

        Role(
            role_id="role.presence",
            name="Presence Service",
            description="Arrival announcement service.",
            allowed_identity_types=frozenset({
                IdentityType.SERVICE,
            }),
            permission_ids=frozenset({
                "permission.presence.announce",
            }),
        ),

    ]

    for role in roles:

        repository.add_role(role)

        identities = [

            Identity(
                identity_id="occupant.jaiden",
                display_name="Jaiden",
                identity_type=IdentityType.OCCUPANT,
                role_ids=frozenset({
                    "role.household_owner",
                }),
            ),

            Identity(
                identity_id="guest.visitor",
                display_name="Development Guest",
                identity_type=IdentityType.GUEST,
                role_ids=frozenset({
                    "role.household_guest",
                }),
                expires_at=(
                        datetime.now(timezone.utc)
                        + timedelta(hours=24)
                ),
            ),

            Identity(
                identity_id="service.intelligence",
                display_name="ESTATE Intelligence",
                identity_type=IdentityType.SERVICE,
                role_ids=frozenset({
                    "role.intelligence",
                }),
            ),

            Identity(
                identity_id="service.presence",
                display_name="ESTATE Presence",
                identity_type=IdentityType.SERVICE,
                role_ids=frozenset({
                    "role.presence",
                }),
            ),

        ]

    for identity in identities:

        repository.add_identity(identity)