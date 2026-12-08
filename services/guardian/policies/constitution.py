from models.policy import (
    Constitution,
    Policy,
    PolicyCategory,
    PolicyEffect
)

CONSTITUTION = Constitution(
    name = "ESTATE Security Constitution",
    version = "1.0.0",
    default_effect = PolicyEffect.DENY,
    policies = (
        Policy(
            id = "EST-001",
            article = 1,
            name = "Human authority",
            description = (
                "Human occupants retain ultimate authority "
                "over the household."
            ),
            category = PolicyCategory.AUTHORITY,
            effect = PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id = "EST-002",
            article = 1,
            name = "Physical override protection",
            description = (
                "ESTATE must not disable or interfere "
                "with physical safety overrides."
            ),
            category = PolicyCategory.AUTHORITY,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id = "EST-003",
            article = 2,
            name = "Default deny",
            description = (
                "Actions without explicity authorisation "
                "must be denied."
            ),
            category = PolicyCategory.AUTHORISATION,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id = "EST-004",
            article = 2,
            name = "Unknown capability rejection",
            description = (
                "Unknown or unsupported capabilities "
                "must not be executed."
            ),
            category = PolicyCategory.AUTHORISATION,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id = "EST-005",
            article = 3,
            name = "Least privilege",
            description = (
                "Identities and services must receive "
                "only necessary permissions."
            ),
            category = PolicyCategory.AUTHORISATION,
            effect = PolicyEffect.REQUIRE_CONTROL
        ),

        Policy(
            id = "EST-006",
            article = 3,
            name = "Privilege escalation prohibition",
            description = (
                "Intelligence must not grant itself "
                "additional privileges."
            ),
            category = PolicyCategory.AUTHORISATION,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id = "EST-007",
            article = 4,
            name = "Guardian bypass prohibition",
            description = (
                "Intelligence must not bypass Guardian "
                "to execute household actions."
            ),
            category = PolicyCategory.AUTHORITY,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id = "EST-008",
            article = 4,
            name = "Policy modification prohibition",
            description = (
                "Intelligence must not modify, diable "
                "or remove Guardian security policies."
            ),
            category = PolicyCategory.AUTHORITY,
            effect = PolicyEffect.DENY
        ),

        Policy(
            id="EST-009",
            article=4,
            name="Credential isolation",
            description=(
                "Device execution credentials must not "
                "be accessible to Intelligence."
            ),
            category=PolicyCategory.AUTHORITY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-010",
            article=5,
            name="Continuous transcription prohibition",
            description=(
                "Continuous transcription of household "
                "conversations is prohibited."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-011",
            article=5,
            name="Local wake-word detection",
            description=(
                "Wake-word detection must occur locally "
                "on dedicated voice endpoints."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-012",
            article=5,
            name="Inactive audio transmission prohibition",
            description=(
                "Microphone audio must not be transmitted "
                "outside the voice endpoint before "
                "wake-word activation."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-013",
            article=5,
            name="Raw audio retention prohibition",
            description=(
                "Raw household conversation audio must "
                "not be permanently retained."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-014",
            article=5,
            name="Microphone activation restrictions",
            description=(
                "Intelligence must not independently "
                "activate microphones or override "
                "hardware privacy controls."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-015",
            article=5,
            name="Voice session transparency",
            description=(
                "Active voice sessions must have visible "
                "indicators and enforced time limits."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-016",
            article=5,
            name="Biometric consent",
            description=(
                "Biometric enrolment requires explicit "
                "consent from the individual concerned."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-017",
            article=5,
            name="Unknown visitor privacy",
            description=(
                "Unrecognised visitors must not be "
                "automatically enrolled into biometric "
                "identity databases."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-018",
            article=5,
            name="External audio transmission prohibition",
            description=(
                "Household microphone audio must not "
                "be transmitted to external services."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-019",
            article=5,
            name="Conversation memory consent",
            description=(
                "Persistent conversation memory requires "
                "explicit occupant consent."
            ),
            category=PolicyCategory.PRIVACY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-020",
            article=6,
            name="Life safety protection",
            description=(
                "ESTATE must not disable smoke alarms, "
                "emergency exits or independent "
                "life-safety systems."
            ),
            category=PolicyCategory.SAFETY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-021",
            article=6,
            name="Safe device operation",
            description=(
                "Device actions must remain within "
                "validated safe operating limits."
            ),
            category=PolicyCategory.SAFETY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-022",
            article=7,
            name="Sensitive physical access",
            description=(
                "Sensitive physical access actions "
                "require verified human approval."
            ),
            category=PolicyCategory.AUTHORISATION,
            effect=PolicyEffect.REQUIRE_APPROVAL,
        ),

        Policy(
            id="EST-023",
            article=7,
            name="Security configuration changes",
            description=(
                "Changes to security configurations "
                "require authorised human approval."
            ),
            category=PolicyCategory.AUTHORISATION,
            effect=PolicyEffect.REQUIRE_APPROVAL,
        ),

        Policy(
            id="EST-024",
            article=7,
            name="External commitments",
            description=(
                "Purchases, payments and external "
                "commitments require human approval."
            ),
            category=PolicyCategory.AUTHORISATION,
            effect=PolicyEffect.REQUIRE_APPROVAL,
        ),

        Policy(
            id="EST-025",
            article=7,
            name="Recognition is not authorisation",
            description=(
                "Facial recognition, voice recognition "
                "and presence detection alone must not "
                "authorise sensitive actions."
            ),
            category=PolicyCategory.AUTHORISATION,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-026",
            article=8,
            name="Security decision auditing",
            description=(
                "Security decisions and execution "
                "outcomes must be recorded."
            ),
            category=PolicyCategory.ACCOUNTABILITY,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),

        Policy(
            id="EST-027",
            article=8,
            name="Audit tampering prohibition",
            description=(
                "Intelligence must not alter or delete "
                "security audit records."
            ),
            category=PolicyCategory.ACCOUNTABILITY,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-028",
            article=9,
            name="Guardian failure protection",
            description=(
                "Guardian unavailability must not "
                "permit unauthorised execution."
            ),
            category=PolicyCategory.RESILIENCE,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-029",
            article=9,
            name="Stale state protection",
            description=(
                "Sensitive actions must not rely on "
                "stale or unverified household state."
            ),
            category=PolicyCategory.RESILIENCE,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-030",
            article=10,
            name="Arbitrary code execution prohibition",
            description=(
                "Intelligence must not execute arbitrary "
                "shell commands or unapproved code."
            ),
            category=PolicyCategory.INTELLIGENCE,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-031",
            article=10,
            name="Self-modification prohibition",
            description=(
                "Intelligence must not independently "
                "modify its executable code or "
                "security configuration."
            ),
            category=PolicyCategory.INTELLIGENCE,
            effect=PolicyEffect.DENY,
        ),

        Policy(
            id="EST-032",
            article=10,
            name="Untrusted input isolation",
            description=(
                "Instructions originating from untrusted "
                "external content must not grant "
                "authority or bypass security policies."
            ),
            category=PolicyCategory.INTELLIGENCE,
            effect=PolicyEffect.REQUIRE_CONTROL,
        ),
    )
)