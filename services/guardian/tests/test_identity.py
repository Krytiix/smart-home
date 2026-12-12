from datetime import datetime, timedelta, timezone

import pytest

from pydantic import ValidationError

from models.identity import (
    Identity,
    IdentityType,
    IdentityStatus,
)

from models.role import Role

from models.permission import (
    Permission,
    PermissionEffect,
)

from models.action import ActionOrigin
from models.capability import Capability

from repositories.identity_repository import (
    IdentityRepository,
)

from services.identity_service import (
    IdentityService,
)

from security.development_identities import (
    provision_development_identities,
)


@pytest.fixture
def repository():

    repository = IdentityRepository()

    provision_development_identities(
        repository
    )

    return repository


@pytest.fixture
def identity_service(repository):

    return IdentityService(repository)

def test_create_occupant_identity():

    identity = Identity(
        identity_id="occupant.test",
        display_name="Test Occupant",
        identity_type=IdentityType.OCCUPANT,
    )

    assert identity.is_active()

    assert identity.status == IdentityStatus.ACTIVE


def test_unknown_identity_rejected():

    with pytest.raises(ValidationError):

        Identity(
            identity_id="unknown.test",
            display_name="Unknown",
            identity_type=IdentityType.UNKNOWN,
        )


def test_guest_requires_expiry():

    with pytest.raises(ValidationError):

        Identity(
            identity_id="guest.test",
            display_name="Guest",
            identity_type=IdentityType.GUEST,
        )


def test_invalid_expiry_rejected():

    with pytest.raises(ValidationError):

        Identity(
            identity_id="guest.test",
            display_name="Guest",
            identity_type=IdentityType.GUEST,
            expires_at=(
                    datetime.now(timezone.utc)
                    - timedelta(hours=1)
            ),
        )


def test_expired_guest_inactive():

    now = datetime.now(timezone.utc)

    identity = Identity(
        identity_id="guest.expired",
        display_name="Expired Guest",
        identity_type=IdentityType.GUEST,
        created_at=now - timedelta(hours=2),
        expires_at=now - timedelta(hours=1),
    )

    assert identity.is_active() is False


def test_suspended_identity_inactive():

    identity = Identity(
        identity_id="occupant.test",
        display_name="Test Occupant",
        identity_type=IdentityType.OCCUPANT,
        status=IdentityStatus.SUSPENDED,
    )

    assert identity.is_active() is False


def test_revoked_identity_inactive():

    identity = Identity(
        identity_id="occupant.test",
        display_name="Test Occupant",
        identity_type=IdentityType.OCCUPANT,
        status=IdentityStatus.REVOKED,
    )

    assert identity.is_active() is False


def test_identity_immutable():

    identity = Identity(
        identity_id="occupant.test",
        display_name="Test Occupant",
        identity_type=IdentityType.OCCUPANT,
    )

    with pytest.raises(ValidationError):

        identity.status = IdentityStatus.REVOKED

def test_development_identities_created(repository):

    assert len(repository.list_identities()) == 4


def test_development_roles_created(repository):

    assert len(repository.list_roles()) == 4


def test_development_permissions_created(repository):

    assert len(repository.list_permissions()) == 5


def test_get_identity(repository):

    identity = repository.get_identity(
        "occupant.jaiden"
    )

    assert identity is not None

    assert identity.identity_type == (
        IdentityType.OCCUPANT
    )


def test_unknown_identity_returns_none(repository):

    assert repository.get_identity(
        "occupant.nonexistent"
    ) is None


def test_duplicate_identity_rejected(repository):

    identity = repository.get_identity(
        "occupant.jaiden"
    )

    with pytest.raises(ValueError):

        repository.add_identity(identity)


def test_unknown_role_rejected(repository):

    identity = Identity(
        identity_id="occupant.test",
        display_name="Test",
        identity_type=IdentityType.OCCUPANT,
        role_ids=frozenset({
            "role.nonexistent",
        }),
    )

    with pytest.raises(ValueError):

        repository.add_identity(identity)


def test_incompatible_role_rejected(repository):

    identity = Identity(
        identity_id="guest.test",
        display_name="Guest",
        identity_type=IdentityType.GUEST,
        expires_at=(
                datetime.now(timezone.utc)
                + timedelta(hours=1)
        ),
        role_ids=frozenset({
            "role.household_owner",
        }),
    )

    with pytest.raises(ValueError):

        repository.add_identity(identity)


def test_unknown_permission_rejected(repository):

    role = Role(
        role_id="role.test",
        name="Test Role",
        description="Invalid permission reference.",
        allowed_identity_types=frozenset({
            IdentityType.OCCUPANT,
        }),
        permission_ids=frozenset({
            "permission.nonexistent",
        }),
    )

    with pytest.raises(ValueError):

        repository.add_role(role)


def test_revoked_identity_cannot_reactivate(repository):

    repository.set_identity_status(
        "occupant.jaiden",
        IdentityStatus.REVOKED,
    )

    with pytest.raises(ValueError):

        repository.set_identity_status(
            "occupant.jaiden",
            IdentityStatus.ACTIVE,
        )

def test_permission_requires_targets():

    with pytest.raises(ValidationError):

        Permission(
            permission_id="permission.test",
            name="Test Permission",
            capability=Capability.LIGHT_TURN_ON,
            target_ids=frozenset(),
            allowed_origins=frozenset({
                ActionOrigin.DASHBOARD,
            }),
        )


def test_permission_requires_origins():

    with pytest.raises(ValidationError):

        Permission(
            permission_id="permission.test",
            name="Test Permission",
            capability=Capability.LIGHT_TURN_ON,
            target_ids=frozenset({
                "light.living_room",
            }),
            allowed_origins=frozenset(),
        )


@pytest.mark.parametrize(
    "target",
    [
        "*",
        "light.*",
        "lock.*",
        "invalid_target",
    ],
)
def test_wildcard_permissions_rejected(target):

    with pytest.raises(ValidationError):

        Permission(
            permission_id="permission.test",
            name="Test Permission",
            capability=Capability.LIGHT_TURN_ON,
            target_ids=frozenset({target}),
            allowed_origins=frozenset({
                ActionOrigin.DASHBOARD,
            }),
        )


def test_permission_defaults_to_deny():

    permission = Permission(
        permission_id="permission.test",
        name="Test Permission",
        capability=Capability.LIGHT_TURN_ON,
        target_ids=frozenset({
            "light.living_room",
        }),
        allowed_origins=frozenset({
            ActionOrigin.DASHBOARD,
        }),
    )

    assert permission.effect == PermissionEffect.DENY

def test_get_active_identity(identity_service):

    identity = identity_service.get_active_identity(
        "occupant.jaiden"
    )

    assert identity is not None


def test_suspended_identity_rejected(
        repository,
        identity_service,
):

    repository.set_identity_status(
        "occupant.jaiden",
        IdentityStatus.SUSPENDED,
    )

    assert identity_service.get_active_identity(
        "occupant.jaiden"
    ) is None


def test_get_owner_roles(identity_service):

    roles = identity_service.get_identity_roles(
        "occupant.jaiden"
    )

    assert len(roles) == 1

    assert roles[0].role_id == (
        "role.household_owner"
    )


def test_get_owner_permissions(identity_service):

    permissions = (
        identity_service.get_identity_permissions(
            "occupant.jaiden"
        )
    )

    capabilities = {
        permission.capability
        for permission in permissions
    }

    assert Capability.LIGHT_TURN_ON in capabilities

    assert Capability.LOCK_UNLOCK in capabilities


def test_guest_has_no_unlock_grant(identity_service):

    permissions = (
        identity_service.get_identity_permissions(
            "guest.visitor"
        )
    )

    assert all(
        permission.capability != Capability.LOCK_UNLOCK
        for permission in permissions
    )


def test_intelligence_restricted_permissions(
        identity_service,
):

    permissions = (
        identity_service.get_identity_permissions(
            "service.intelligence"
        )
    )

    assert len(permissions) == 1

    assert permissions[0].capability == (
        Capability.LIGHT_TURN_ON
    )

    assert permissions[0].target_ids == frozenset({
        "light.living_room",
    })


def test_presence_announcement_permissions(
        identity_service,
):

    permissions = (
        identity_service.get_identity_permissions(
            "service.presence"
        )
    )

    assert len(permissions) == 1

    assert permissions[0].capability == (
        Capability.ANNOUNCEMENT_SPEAK
    )


def test_unknown_identity_has_no_permissions(
        identity_service,
):

    assert identity_service.get_identity_permissions(
        "occupant.nonexistent"
    ) == ()


def test_revoked_identity_has_no_permissions(
        repository,
        identity_service,
):

    repository.set_identity_status(
        "occupant.jaiden",
        IdentityStatus.REVOKED,
    )

    assert identity_service.get_identity_permissions(
        "occupant.jaiden"
    ) == ()