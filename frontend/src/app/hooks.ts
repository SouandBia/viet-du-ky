import { useCallback, useEffect, useState } from 'react'
import { explain, read } from '../api/client'

export function useResource<T>(path: string | null) {
  const [state, setState] = useState<{ path: string; data?: T; error?: string }>()
  const [revision, setRevision] = useState(0)
  const reload = useCallback(() => setRevision((value) => value + 1), [])
  useEffect(() => {
    if (!path) return
    let active = true
    read<T>(path).then((data) => {
      if (active) setState({ path, data })
    }).catch((error) => {
      if (active) setState({ path, error: explain(error) })
    })
    return () => { active = false }
  }, [path, revision])
  return { ...((state?.path === path) ? state : {}), reload }
}

export function useMutation(after: () => void = () => {}) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function run(action: () => Promise<unknown>) {
    setBusy(true)
    setError('')
    try { await action(); after() }
    catch (err) { setError(explain(err)) }
    finally { setBusy(false) }
  }
  return { busy, error, run }
}
