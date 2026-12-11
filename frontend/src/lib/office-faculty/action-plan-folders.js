const ACTION_PLAN_LABEL = 'Action Plan for Faculty (Form E)'
const ACTION_PLAN_TITLE = 'Upload Action Plan'
const ACTION_PLAN_BUTTON = ACTION_PLAN_TITLE

function actionPlanCategory(categories) {
  return (categories ?? []).find((item) => item.name === ACTION_PLAN_LABEL) ?? null
}

function folderItems(folder) {
  return [...(folder.items ?? []), ...(folder.folders ?? []).flatMap(folderItems)]
}

// Every file in the Action Plan section, including any inside folders.
function actionPlanItems(category) {
  return category ? folderItems(category) : []
}

export { ACTION_PLAN_BUTTON, ACTION_PLAN_LABEL, ACTION_PLAN_TITLE, actionPlanCategory, actionPlanItems }
