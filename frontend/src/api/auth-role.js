import { request } from './request.js'

function saveActing(context) {
  return request('/api/auth/role', {
    method: 'POST',
    json: context,
    fallback: 'Could not switch role',
  })
}

export default saveActing
