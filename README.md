# Engineering AI Calculator

A Python/Kivy Android calculator for mathematics and introductory electrical engineering.

## Current application modules
- Safe numeric scientific expression evaluation
- Symbolic differentiation and integration
- Equation solving for an expression equal to zero
- Basic DC electrical calculations using Ohm's law and power relations
- Dark mobile-first interface with animated actions and horizontal mode navigation
- Clear input validation and readable result output

## Engineering scope and limitations
This is an evolving engineering calculator, not a conversational AI model or a validated engineering design package. AC phasor analysis, three-phase systems, graph plotting, matrices and differential-equation modules are not yet included. Independently verify safety-critical engineering results.

## Build and test
The GitHub Actions workflow runs the calculation-engine regression tests before building the Android debug APK. It runs for pushes to `main`, `enhancement/**`, and `maintenance/**` branches.

1. Open the repository's **Actions** tab.
2. Select **Build Android APK**.
3. Open the run for the required branch.
4. When the run succeeds, download the `engineering-ai-calculator-debug-apk` artifact.
5. Extract the ZIP and install the APK on an Android device.

## Safe development
Feature work is done on a separate enhancement branch. The stable `main` branch is not changed until the changes have been reviewed and the build has passed.
