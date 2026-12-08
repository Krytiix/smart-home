import hashlib
import json
from models.policy import (
    Constitution,
    Policy,
    PolicyCategory,
    PolicyEffect
)
from policies.constitution import CONSTITUTION


class PolicyService:
    def __init__(self, constitution: Constitution):
        self._constitution = constitution

    def get_constitution(self) -> Constitution:
        return self._constitution

    def get_policies(
            self,
            category: PolicyCategory | None = None,
            effect: PolicyEffect | None = None
    ) -> tuple[Policy, ...]:

        policies = self._constitution.policies

        if category is not None:
            policies = tuple(
                policy
                for policy in policies
                if policy.category == category
            )

        if effect is not None:
            policies = tuple(
                policy
                for policy in policies
                if policy.effect == effect
            )

        return policies

    def get_policy(self, policy_id: str) -> Policy | None:
        return next(
            (
                policy
                for policy in self._constitution.policies
                if policy.id == policy_id
            ),
            None,
        )

    def get_integrity_hash(self) -> str:
        payload = json.dumps(
            self._constitution.model_dump(mode = "json"),
            sort_keys = True,
            separators = (",", ":"),
            ensure_ascii = False
        )

        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()

policy_service = PolicyService(CONSTITUTION)