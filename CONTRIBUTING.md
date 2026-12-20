# Contributing to Ocean OS

Thank you for helping. Ocean OS is a desktop Linux distribution built on Arch
Linux, published by MV1 (Metallic V1) under the GNU General Public License,
version 3 or later (see [LICENSE](LICENSE)).

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first. For security
problems, do not open a public issue: see [SECURITY.md](SECURITY.md).

## Ways to help

* **Report a bug** with the bug report form (Issues > New issue).
* **Suggest a feature** with the feature request form.
* **Send a fix or a new feature** as a pull request.

## Before you start

Ocean OS is pre-release. The ISO has not yet been built or tested in a virtual
machine, so please read [known issues](docs/releases/KNOWN_ISSUES.md) to see
what is already known. For larger changes, open an issue first so we can agree
on the approach.

## Build the ISO

You need Linux with Docker (or Arch Linux), about 20 GB of free disk space, and
internet access to the Arch mirrors and the AUR. The full steps are in
[docs/BUILD_INSTRUCTIONS.md](docs/BUILD_INSTRUCTIONS.md).

```bash
./docker-build.sh          # any Linux with Docker
sudo ./build.sh            # on Arch Linux itself
```

The ISO appears in `out/`.

## Run the tests

Run these from the repository root. They need Python 3 and, for the icon tests,
`pillow` and `cairosvg`:

```bash
python3 -m pip install --user pillow cairosvg
python3 tests/lint_profile.py    # static checks of the build profile, must report 0 failures
python3 tests/test_shift.py
python3 tests/test_icons.py
python3 tests/test_desktop.py
python3 tests/test_helper.py
python3 tests/test_hardware.py
python3 tests/test_ai.py
python3 tests/test_update.py
python3 tests/test_welcome.py
python3 tests/test_devkeys.py
python3 tests/test_prowave.py
python3 tests/test_studio.py
```

The same checks run on every push to `main` in GitHub Actions
(`.github/workflows/build-iso.yml`). The `tests/check_packages.sh` script checks
that every package in `profile/packages.x86_64` exists in Arch's repositories;
it runs in CI inside an Arch container, because it needs Arch's mirrors.

To boot a built ISO in a virtual machine, run `./test-in-vm.sh` (UEFI) or
`./test-in-vm.sh bios`. Test boot changes such as Ocean Shift, the installer, and
disk encryption in a virtual machine first, and never write a test ISO to a disk
that holds data.

## Pull requests

1. Fork the repository, or create a branch if you have write access.
2. Make one focused change per pull request.
3. Run the tests above and make sure they pass.
4. Update [CHANGELOG.md](CHANGELOG.md) for anything a user would notice.
5. Open a pull request and fill in the template. Say what you tested and how.

Maintainers review pull requests and may ask for changes. Please keep the
discussion respectful and on the technical points.

## Licensing of contributions

By submitting a contribution, you agree that it is licensed under the GNU
General Public License, version 3 or later, the same licence as the project.
Do not submit code, icons, or other material that you do not have the right to
license this way. Third-party components are listed in [NOTICE](NOTICE).

The names "Ocean OS", "Metallic V1", and the Ocean logo are trademarks; see
[TRADEMARK.md](TRADEMARK.md) for how they may be used.
