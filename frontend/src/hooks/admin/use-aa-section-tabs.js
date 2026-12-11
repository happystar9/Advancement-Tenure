import { useAaNeedsCount } from './use-aa-upload.js'

// Builds the upload section tabs. Required sections carry how many faculty still need a file once it has loaded.
function useAaSectionTabs(sections, requiredSections) {
  const firstNeeds = useAaNeedsCount(requiredSections[0])
  const secondNeeds = useAaNeedsCount(requiredSections[1])
  const needsByView = {
    [requiredSections[0].view]: firstNeeds,
    [requiredSections[1].view]: secondNeeds,
  }

  return sections.map((section) => {
    const needs = needsByView[section.view]

    return {
      id: section.view,
      label: section.switchLabel,
      title: section.description,
      count: needs?.hasLoaded ? needs.count : undefined,
    }
  })
}

export default useAaSectionTabs
