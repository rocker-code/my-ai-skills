# Spec Delta

## MODIFIED Requirements

### Requirement: Integration with the workflow and review

The planning and implementation/delivery sessions in `develop` and the independent reviewer, when required, SHALL use the pre-flight of the shared test policy, without step, command or new approval checkpoint. The reviewer MUST verify that the focal round was not worth as a large suite, policy divergences were reconciled and pre-existing failures were classified without approving required suite failing. The distributed copies MUST remain identical to the source.

#### Scenario: Synchronized distribution
- **WHEN** the source policy is changed
- **THEN** all copies embedded in the skills and the current global package are identical to the source after synchronization.
