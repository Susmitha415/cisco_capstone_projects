import { useEffect, useState, type FormEvent } from 'react'
import './App.css'

type Device = {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

type DeviceAnalytics = {
  total_devices: number
  online_devices: number
  offline_devices: number
  counts_by_type: Array<{ device_type: string; online: number; offline: number }>
  total_alerts: number
  alert_counts_per_device: Array<{ device_id: string; name: string; alert_count: number }>
  repeated_alert_devices: Array<{ device_id: string; name: string; alert_count: number }>
  latest_alerts: Array<{ device_id: string; name: string; message: string; timestamp: string }>
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [fullInventory, setFullInventory] = useState<Device[]>([])
  const [analytics, setAnalytics] = useState<DeviceAnalytics | null>(null)
  const [analyticsLoading, setAnalyticsLoading] = useState(true)
  const [analyticsError, setAnalyticsError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [formOpen, setFormOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [formMessage, setFormMessage] = useState<{ text: string; kind: 'success' | 'error' } | null>(null)
  const [form, setForm] = useState({
    device_id: '',
    name: '',
    device_type: 'router',
    ip_address: '',
    status: 'online',
  })

  async function loadAnalytics() {
    setAnalyticsLoading(true)
    setAnalyticsError(null)
    try {
      const response = await fetch('/api/analytics/devices')
      if (!response.ok) throw new Error(`Analytics API returned ${response.status}`)
      setAnalytics(await response.json())
    } catch (caught) {
      setAnalyticsError(caught instanceof Error ? caught.message : 'Unable to load analytics')
    } finally {
      setAnalyticsLoading(false)
    }
  }

  async function loadFullInventory() {
    const response = await fetch('/api/devices')
    if (!response.ok) throw new Error(`Device API returned ${response.status}`)
    const data: Device[] = await response.json()
    setFullInventory(data)
  }

  useEffect(() => {
    void loadAnalytics()
    void loadFullInventory().catch((caught) => {
      setError(caught instanceof Error ? caught.message : 'Unable to load devices')
    })
  }, [])

  useEffect(() => {
    const controller = new AbortController()

    async function loadDevices() {
      try {
        setLoading(true)
        setError(null)
        const parameters = new URLSearchParams()
        if (search.trim()) parameters.set('search', search.trim())
        if (statusFilter) parameters.set('status', statusFilter)
        if (typeFilter) parameters.set('device_type', typeFilter)

        const response = await fetch(`/api/devices${parameters.size ? `?${parameters}` : ''}`, {
          signal: controller.signal,
        })
        if (!response.ok) throw new Error(`Device API returned ${response.status}`)
        const data: Device[] = await response.json()
        setDevices(data)
        await loadFullInventory()
      } catch (caught) {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setError(caught instanceof Error ? caught.message : 'Unable to load devices')
      } finally {
        if (!controller.signal.aborted) setLoading(false)
      }
    }

    const timer = window.setTimeout(() => void loadDevices(), search ? 250 : 0)
    return () => {
      window.clearTimeout(timer)
      controller.abort()
    }
  }, [search, statusFilter, typeFilter])

  const onlineCount = fullInventory.filter((device) => device.status === 'online').length
  const offlineCount = fullInventory.filter((device) => device.status === 'offline').length

  async function submitDevice(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSubmitting(true)
    setFormMessage(null)

    try {
      const response = await fetch('/api/devices', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...form,
          device_id: form.device_id.trim(),
          name: form.name.trim(),
          ip_address: form.ip_address.trim(),
        }),
      })

      const payload = await response.json().catch(() => null)
      if (!response.ok) {
        const detail = Array.isArray(payload?.detail)
          ? payload.detail.map((item: { msg?: string }) => item.msg).join(', ')
          : payload?.detail
        throw new Error(detail || `Registration failed with status ${response.status}`)
      }

      setFormMessage({ text: `${payload.name} registered successfully.`, kind: 'success' })
      setForm({ device_id: '', name: '', device_type: 'router', ip_address: '', status: 'online' })
      await Promise.all([loadFullInventory(), loadAnalytics(), (async () => {
        const parameters = new URLSearchParams()
        if (search.trim()) parameters.set('search', search.trim())
        if (statusFilter) parameters.set('status', statusFilter)
        if (typeFilter) parameters.set('device_type', typeFilter)
        const refreshed = await fetch(`/api/devices${parameters.size ? `?${parameters}` : ''}`)
        if (!refreshed.ok) throw new Error('Registered device was saved but the inventory refresh failed')
        setDevices(await refreshed.json())
      })()])
      window.setTimeout(() => setFormOpen(false), 450)
    } catch (caught) {
      setFormMessage({ text: caught instanceof Error ? caught.message : 'Unable to register device', kind: 'error' })
    } finally {
      setSubmitting(false)
    }
  }

  function clearForm() {
    setForm({ device_id: '', name: '', device_type: 'router', ip_address: '', status: 'online' })
    setFormMessage(null)
  }

  return (
    <main className="dashboard-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Operations</p>
          <h1>NetPulse</h1>
        </div>
        <div className="topbar-actions">
          <div className="health-indicator" aria-label="API connection status">
            <span className={error ? 'health-dot error' : 'health-dot'} />
            {error ? 'API unavailable' : 'Live inventory'}
          </div>
          <button className="primary-button" type="button" onClick={() => { setFormMessage(null); setFormOpen(true) }}>
            Add Device
          </button>
        </div>
      </header>

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card">
          <p>Total Devices</p>
          <strong>{loading ? '-' : fullInventory.length}</strong>
        </article>
        <article className="summary-card online">
          <p>Online Devices</p>
          <strong>{loading ? '-' : onlineCount}</strong>
        </article>
        <article className="summary-card offline">
          <p>Offline Devices</p>
          <strong>{loading ? '-' : offlineCount}</strong>
        </article>
      </section>

      <section className="analytics-grid" aria-label="Device analytics">
        <article className="analytics-panel">
          <div className="panel-heading">
            <div><p className="eyebrow">SQL grouped totals</p><h2>Device Analytics</h2></div>
          </div>
          {analyticsLoading && <div className="state-message" role="status">Loading analytics...</div>}
          {analyticsError && <div className="state-message error-state" role="alert">{analyticsError}</div>}
          {!analyticsLoading && !analyticsError && analytics && (
            <div className="distribution-list">
              {analytics.counts_by_type.map((item) => {
                const total = item.online + item.offline
                const onlineWidth = total ? (item.online / total) * 100 : 0
                return (
                  <div className="distribution-row" key={item.device_type}>
                    <div className="distribution-label"><strong>{item.device_type}</strong><span>{item.online} online / {item.offline} offline</span></div>
                    <div className="stacked-bar" aria-label={`${item.device_type}: ${item.online} online, ${item.offline} offline`}>
                      <span className="bar-online" style={{ width: `${onlineWidth}%` }} />
                      <span className="bar-offline" style={{ width: `${100 - onlineWidth}%` }} />
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </article>

        <article className="analytics-panel">
          <div className="panel-heading">
            <div><p className="eyebrow">JOIN and HAVING</p><h2>Alert Analytics</h2></div>
          </div>
          {analyticsLoading && <div className="state-message" role="status">Loading alerts...</div>}
          {!analyticsLoading && !analyticsError && analytics && (
            <div className="alert-analytics">
              <div className="alert-stat"><p>Total alerts</p><strong>{analytics.total_alerts}</strong></div>
              <div className="alert-stat"><p>Repeated devices</p><strong>{analytics.repeated_alert_devices.length}</strong></div>
              <div className="repeat-table">
                <h3>Repeated Alert Devices</h3>
                {analytics.repeated_alert_devices.length === 0 ? <p className="muted">No repeated alerts.</p> : (
                  analytics.repeated_alert_devices.map((item) => <div className="repeat-row" key={item.device_id}><strong>{item.device_id}</strong><span>{item.name}</span><b>{item.alert_count}</b></div>)
                )}
              </div>
              <div className="latest-alerts">
                <h3>Latest Alerts</h3>
                {analytics.latest_alerts.length === 0 ? <p className="muted">No alert records.</p> : analytics.latest_alerts.slice(0, 4).map((item) => (
                  <div className="latest-row" key={`${item.device_id}-${item.timestamp}`}>
                    <span>{item.device_id}</span><strong>{item.message}</strong><time>{new Date(item.timestamp).toLocaleString()}</time>
                  </div>
                ))}
              </div>
            </div>
          )}
        </article>
      </section>

      <section className="inventory-panel" aria-labelledby="inventory-heading">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Network inventory</p>
            <h2 id="inventory-heading">Devices</h2>
          </div>
          <span className="record-count">{devices.length} records</span>
        </div>

        <div className="filter-bar" aria-label="Inventory filters">
          <label>
            Search
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Name or IP address" />
          </label>
          <label>
            Status
            <select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}>
              <option value="">All</option>
              <option value="online">Online</option>
              <option value="offline">Offline</option>
            </select>
          </label>
          <label>
            Device type
            <select value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)}>
              <option value="">All</option>
              <option value="router">Router</option>
              <option value="switch">Switch</option>
              <option value="server">Server</option>
            </select>
          </label>
          <button className="clear-button" type="button" onClick={() => { setSearch(''); setStatusFilter(''); setTypeFilter('') }}>
            Clear Filters
          </button>
        </div>

        {loading && <div className="state-message" role="status">Loading devices...</div>}
        {!loading && error && <div className="state-message error-state" role="alert">{error}</div>}
        {!loading && !error && devices.length === 0 && <div className="state-message">No devices are registered.</div>}

        {!loading && !error && devices.length > 0 && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th scope="col">ID</th>
                  <th scope="col">Name</th>
                  <th scope="col">Type</th>
                  <th scope="col">IP address</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {devices.map((device) => (
                  <tr key={device.device_id}>
                    <td className="device-id">{device.device_id}</td>
                    <td>{device.name}</td>
                    <td className="capitalize">{device.device_type}</td>
                    <td className="ip-address">{device.ip_address}</td>
                    <td>
                      <span className={`status-badge ${device.status}`}>
                        {device.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {formOpen && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setFormOpen(false) }}>
          <section className="device-modal" role="dialog" aria-modal="true" aria-labelledby="add-device-title">
            <div className="modal-heading">
              <div>
                <p className="eyebrow">Device registration</p>
                <h2 id="add-device-title">Add Device</h2>
              </div>
              <button className="icon-button" type="button" aria-label="Close form" onClick={() => setFormOpen(false)}>×</button>
            </div>

            <form onSubmit={submitDevice}>
              <label>
                Device ID
                <input required value={form.device_id} onChange={(event) => setForm({ ...form, device_id: event.target.value })} placeholder="RTR-106" />
              </label>
              <label>
                Device name
                <input required value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} placeholder="Chennai-Edge-Router" />
              </label>
              <div className="form-row">
                <label>
                  Device type
                  <select required value={form.device_type} onChange={(event) => setForm({ ...form, device_type: event.target.value })}>
                    <option value="router">Router</option>
                    <option value="switch">Switch</option>
                    <option value="server">Server</option>
                  </select>
                </label>
                <label>
                  Initial status
                  <select required value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>
                    <option value="online">Online</option>
                    <option value="offline">Offline</option>
                  </select>
                </label>
              </div>
              <label>
                IP address
                <input required value={form.ip_address} onChange={(event) => setForm({ ...form, ip_address: event.target.value })} placeholder="192.168.80.10" />
              </label>

              {formMessage && <div className={`form-message ${formMessage.kind}`} role="status">{formMessage.text}</div>}

              <div className="modal-actions">
                <button className="secondary-button" type="button" onClick={clearForm}>Reset</button>
                <button className="primary-button" type="submit" disabled={submitting}>{submitting ? 'Registering...' : 'Register Device'}</button>
              </div>
            </form>
          </section>
        </div>
      )}
    </main>
  )
}

export default App
