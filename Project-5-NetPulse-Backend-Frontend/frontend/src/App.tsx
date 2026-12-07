import { useEffect, useState } from 'react'
import './App.css'

type Device = {
  device_id: string
  name: string
  device_type: 'router' | 'switch' | 'server'
  ip_address: string
  status: 'online' | 'offline'
}

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()

    async function loadDevices() {
      try {
        setLoading(true)
        setError(null)
        const response = await fetch('/api/devices', { signal: controller.signal })
        if (!response.ok) throw new Error(`Device API returned ${response.status}`)
        const data: Device[] = await response.json()
        setDevices(data)
      } catch (caught) {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setError(caught instanceof Error ? caught.message : 'Unable to load devices')
      } finally {
        if (!controller.signal.aborted) setLoading(false)
      }
    }

    void loadDevices()
    return () => controller.abort()
  }, [])

  const onlineCount = devices.filter((device) => device.status === 'online').length
  const offlineCount = devices.filter((device) => device.status === 'offline').length

  return (
    <main className="dashboard-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Operations</p>
          <h1>NetPulse</h1>
        </div>
        <div className="health-indicator" aria-label="API connection status">
          <span className={error ? 'health-dot error' : 'health-dot'} />
          {error ? 'API unavailable' : 'Live inventory'}
        </div>
      </header>

      <section className="summary-grid" aria-label="Device summary">
        <article className="summary-card">
          <p>Total Devices</p>
          <strong>{loading ? '-' : devices.length}</strong>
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

      <section className="inventory-panel" aria-labelledby="inventory-heading">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Network inventory</p>
            <h2 id="inventory-heading">Devices</h2>
          </div>
          <span className="record-count">{devices.length} records</span>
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
    </main>
  )
}

export default App
