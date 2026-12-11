import { useEffect, useState } from 'react'
import { fetchFacultyPerson } from '../../api/auth.js'
import learnCurrentPlace from '../../lib/learn/learn-current-place.js'

function useLearnPlace(facultyId, dossier) {
  const [person, setPerson] = useState(null)

  useEffect(() => {
    if (!facultyId) {
      return undefined
    }

    let isCancelled = false

    fetchFacultyPerson(facultyId)
      .then((found) => {
        if (isCancelled) {
          return
        }

        setPerson(found || null)
      })
      .catch(() => {})

    return () => {
      isCancelled = true
    }
  }, [facultyId])

  return learnCurrentPlace(dossier, person)
}

export default useLearnPlace
