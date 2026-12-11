// Groups the email settings for the page and works out which ones were edited.

function groupSettings(settings) {
  const groups = []

  for (const setting of settings || []) {
    let group = groups.find((item) => item.name === setting.group)

    if (!group) {
      group = { name: setting.group, settings: [] }
      groups.push(group)
    }

    group.settings.push(setting)
  }

  return groups
}

function draftFrom(settings) {
  return Object.fromEntries((settings || []).map((setting) => [setting.key, setting.value]))
}

// Only the values that differ from what was loaded, so saving sends no more than was edited.
function changedValues(settings, draft) {
  const changed = {}

  for (const setting of settings || []) {
    const value = draft[setting.key] ?? ''

    if (value.trim() !== String(setting.value ?? '').trim()) {
      changed[setting.key] = value
    }
  }

  return changed
}

function defaultText(setting) {
  return setting.default === '' ? 'Default: not set' : `Default: ${setting.default}`
}

export { changedValues, defaultText, draftFrom, groupSettings }
