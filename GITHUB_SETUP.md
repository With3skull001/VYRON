# GitHub repository setup

1. Create a new **public** repository named `VYRON` on GitHub.
2. Do not initialize it with a README, license or `.gitignore` because these files are already in this project folder.
3. Extract this package and open PowerShell in the extracted folder.
4. Run:
   ```powershell
   git init
   git add .
   git commit -m "Initial VYRON source release"
   git branch -M main
   git remote add origin https://github.com/DEIN-GITHUB-NAME/VYRON.git
   git push -u origin main
   ```
5. Replace `DEIN-GITHUB-NAME` with your GitHub username.
6. GitHub Actions will build the Windows setup wizard on pushes and pull requests. A version tag (for example `v1.0.2`) triggers a GitHub Release with the installer attached.

## Before publishing
- The repository is prepared with the **MIT License** in `LICENSE`. Confirm the copyright-holder wording is appropriate for the project before publishing.
- Review `THIRD_PARTY_NOTICES.md` and verify all bundled third-party components and licenses.
- Decide whether the repository should remain a beta project or use a stable release label.
- Consider code signing the installer before distributing it broadly. Unsigned builds may trigger Windows SmartScreen warnings.
