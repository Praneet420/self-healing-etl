# OPA policies (optional)

The stack in `infrastructure/docker-compose.yaml` mounts this directory read-only into the Open Policy Agent container as `/policies`.

Add Rego bundles here for pipeline or data compliance checks used by `pipeline/compliance/opa_policy_handler.py`. A placeholder rule keeps the directory meaningful for fresh clones.

See also `docs/compliance_security.md`.
