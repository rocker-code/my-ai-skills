## Context

The four current entries distribute copies generated from a Web protocol. The global installer lists directories with `SKILL.md` and already removes retired links whose property you can verify.

## Goals / Non-Goals

Allow the same flow of authorship with a Web connector or GitHub integration of CLI. Preserve the conventions of each project and keep the solution steps in OpenSpec.

## Decisions

- Use `protocol/ISSUE_AUTHORING.md` as a single source. Distribute copies generated with the two skills for isolated installation and point web projects directly to the source in `main`.
- Leave on the skills only the selection and own steps of creation or refinement. Concentrate on the protocol the common requirements and the conditional sections.
- Use domain language, a checkable delivery by issue and explicit dependencies, principles observed in [to-tickets](https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md), with [license MIT](https://github.com/mattpocock/skills/blob/main/LICENSE). The writing is proper and the package follows using OpenSpec to plan the solution.
- Reuse the installer's checkable selection and cleaning. Update the distribution test to cover the upgrade from an installation with both retired entries.

## Risks / Trade-offs

- Already copied web configuration can point to removed files. Publish full replacement instructions after merge.
- Generated copies can diverge. Check bytes against source and stability of two synchronisations.
