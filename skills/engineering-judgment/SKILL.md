---
name: engineering-judgment
description: Keep implementation and verification proportional to the approved outcome and the actual behavior of the system. Use during delivery to decide which discovered scenarios to handle now, defer, or drop.
---

# Engineering judgment

Read the approved outcome and acceptance criteria, then inspect the affected code paths, contracts, and existing tests. Follow the decisions already made. Ground new concerns in evidence such as a reachable call path, a supported input, or an existing contract.

- **Handle now** when the scenario is required by the approved outcome or the change could break a supported behavior, contract, or safety property. Reuse the existing path where it fits. Choose the smallest sufficient change and verify the affected behavior. Keep mandatory checks.
- **Defer** a real, independently valuable improvement that the current delivery can safely leave for later. Record its evidence and value in the existing handoff under the incremental delivery policy.
- **Drop** scenarios that depend only on imagined inputs, future integrations, or requirements the product has never agreed to. Leave them out of the code, tests, and backlog. Revisit the decision if new evidence shows they matter.

For a material uncertainty, do the smallest targeted check that can resolve it. Ask the owner only when the evidence leaves a material decision unresolved, and use the existing change process if approved scope must change. Apply this guidance within the current work without an extra review or approval step.

For example, when removing an agreed list of skills, update the active references and check that the package still installs and resolves the remaining skills. A live dependency on a removed skill calls for a fix within the agreed scope or a decision if the scope must change. A hypothetical legacy consumer alone does not justify a compatibility layer or a new approval.
