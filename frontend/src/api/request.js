import { apiFetch } from './auth-token.js'
import { viewerQuery } from './viewer-query.js'
import { removeMasqueradeSession } from '../lib/masquerade/masquerade-session.js'

const LOGIN_PATH = '/login'

function sendToLogin() {
  if (window.location.pathname === LOGIN_PATH) {
    return
  }

  removeMasqueradeSession()
  window.location.assign(LOGIN_PATH)
}

async function readJson(response, fallback) {
  const payload = await response.json().catch(() => null)

  if (response.status === 401) {
    sendToLogin()
  }

  if (!response.ok) {
    const error = new Error(payload?.error || fallback)

    error.status = response.status
    throw error
  }

  return payload
}

async function request(path, options = {}) {
  const {
    method = 'GET',
    viewer,
    json,
    file,
    fields,
    body: formBody,
    fallback = 'Request failed',
    emptyOn = [],
  } = options
  const headers = {}
  let body

  if (formBody) {
    body = formBody
  } else if (json !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(json)
  } else if (file) {
    body = new FormData()
    body.append('file', file)

    if (fields && typeof fields === 'object') {
      Object.entries(fields).forEach(function appendField([key, value]) {
        if (value != null && value !== '') {
          body.append(key, String(value))
        }
      })
    }
  }

  const response = await apiFetch(`${path}${viewerQuery(viewer)}`, {
    method,
    headers,
    body,
  })

  if (emptyOn.includes(response.status)) {
    return null
  }

  return readJson(response, fallback)
}

export { request }
