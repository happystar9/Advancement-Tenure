export function countCategoryItems(node) {
  const itemCount = node?.items?.length ?? 0
  const nestedFolders = node?.folders ?? []

  return nestedFolders.reduce(function sumFolderFiles(total, folder) {
    return total + countCategoryItems(folder)
  }, itemCount)
}
