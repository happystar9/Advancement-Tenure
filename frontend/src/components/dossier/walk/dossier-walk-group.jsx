import LandingBackButton from '../../landing/landing-back-button.jsx'
import RowCard, { RowCardList } from '../../row-card.jsx'
import { canUploadCategory, displayNameFor } from '../../../lib/dossier/explorer/dossier-explorer-folders.js'
import DossierTreeFolder from '../explorer/dossier-tree-folder.jsx'

function DossierWalkGroup({
  group,
  categories,
  canAdd = false,
  onAdd,
  onDeleteDoc,
  onDeleteFolder,
  onBack,
  footer = null,
  className = 'mt-8',
}) {
  return (
    <div className={className}>
      {onBack ? <LandingBackButton onClick={onBack} /> : null}

      <RowCard
        className={onBack ? 'mt-4' : ''}
        borderClass="border-2 border-badger-300"
        surfaceClass="bg-badger-50"
      >
        {group.notice ? (
          <div className="border-b border-badger-100 bg-badger-50/80 px-4 py-3">
            <p className="text-sm font-medium text-red-700">{group.notice}</p>
          </div>
        ) : null}
        <RowCardList>
          {categories.map((category, index) => {
            const categoryCanAdd = canAdd && canUploadCategory(category, { allowedLabels: group?.uploadLabels })

            return (
              <li key={category.id}>
                <DossierTreeFolder
                  folder={category}
                  displayName={displayNameFor(category.name)}
                  categoryId={category.id}
                  startsOpen={index === 0}
                  canAdd={categoryCanAdd}
                  onAdd={onAdd}
                  onDeleteDoc={categoryCanAdd ? onDeleteDoc : null}
                  onDeleteFolder={categoryCanAdd ? onDeleteFolder : null}
                  requirement={category.requirement}
                  shouldWarnWhenEmpty={false}
                  surfaceClass="bg-badger-50"
                />
              </li>
            )
          })}
        </RowCardList>
        {footer ? <div className="flex justify-end border-t border-badger-100 px-4 py-3">{footer}</div> : null}
      </RowCard>
    </div>
  )
}

export default DossierWalkGroup
