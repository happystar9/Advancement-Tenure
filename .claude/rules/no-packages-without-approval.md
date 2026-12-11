# No packages without approval

Never add, upgrade, or remove packages unless the user explicitly approves it in this conversation.

- Do not run package managers to change dependencies (`npm`, `pnpm`, `yarn`, `pip`, `composer`, and similar).
- Do not edit `package.json`, lockfiles, or other dependency manifests to add, upgrade, or remove a package.
- Do not install a new package as a workaround. Ask first, wait for a yes, then proceed.
- Listing already-installed packages or using existing dependencies is allowed.
