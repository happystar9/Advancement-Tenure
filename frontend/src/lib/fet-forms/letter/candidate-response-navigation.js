import openInNewTab from '../../open-in-new-tab.js'

const PREVIEW_SECTIONS = new Set(['observation', 'comprehensive', 'dean', 'chair'])

function openMaterialPreview(section, itemId = '') {
  const url = new URL(window.location.href)
  url.searchParams.set('view', 'fet-material-preview')
  url.searchParams.set('material', section)
  url.searchParams.delete('responseSection')

  if (itemId) {
    url.searchParams.set('responseItem', itemId)
  } else {
    url.searchParams.delete('responseItem')
  }

  openInNewTab(url.toString())
}

function closeMaterialPreview() {
  window.close()
}

export {
  PREVIEW_SECTIONS,
  closeMaterialPreview,
  openMaterialPreview,
}
