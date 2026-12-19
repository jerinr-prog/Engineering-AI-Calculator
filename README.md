# Engineering AI Calculator

A Python/Kivy Android starter app for scientific and engineering calculations.

## Current features
- Safe numeric scientific expression evaluator
- Symbolic differentiation
- Symbolic indefinite integration
- Solve an expression equal to zero
- Basic DC electrical calculations using Ohm's law and power relations

## Important limitations
This is an initial prototype, not a complete AI assistant and not a validated engineering design tool.
It does not yet include matrices, differential-equation solving, graph plotting, AC phasor analysis,
three-phase systems, mechanical engineering modules, or a conversational AI model.
Always independently verify safety-critical engineering results.

## Build APK using GitHub Actions (phone-friendly)
1. Create a GitHub repository and upload/push all files from this project.
2. Keep the workflow file at `.github/workflows/build-apk.yml`.
3. Open the repository's **Actions** tab.
4. Select **Build Android APK** and run the workflow (or push to `main`).
5. When the run completes, open its **Artifacts** section and download
   `engineering-ai-calculator-debug-apk`.
6. Extract the ZIP and install the APK on your Android phone.

The first cloud build may take several minutes and can fail if Android packaging dependencies
change. Read the build log; do not delete the repository if a build fails.

## Local development
Python dependencies: Kivy and SymPy.
The Android APK is built by Buildozer / python-for-android in the GitHub Actions workflow.
