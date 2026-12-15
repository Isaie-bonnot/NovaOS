# Contributing to NovaOS

Thanks for taking an interest in NovaOS. The project is in its early stages, so clarity and reproducibility matter more than the number of features.

## Before changing code

1. Read [the architecture](docs/ARCHITECTURE.md).
2. Check [the roadmap](docs/ROADMAP.md) to understand the current milestone.
3. Read [the engineering decisions](docs/DECISIONS.md).
4. Prefer a small change that can be built or tested independently.

## Code guidelines

- Use clear names and straightforward control flow.
- Document non-obvious low-level behavior.
- Keep architecture-specific code separate from shared code.
- Check return values and error conditions.
- Avoid introducing dependencies without explaining why they are needed.
- Do not add placeholder implementations that look functional but are not.

## Changes

- Explain the problem a change solves.
- Include build or test instructions.
- Update documentation when an interface or design decision changes.
- Do not claim a roadmap item is complete until it has been tested.

## Current development stage

The current target is the x86-64 UEFI proof of life. Contributions to unrelated future subsystems should not distract from making this first boot stage reproducible.
