import { useEffect, useMemo, useState } from 'react'
import axios from 'axios'
import {
  Activity,
  AlertCircle,
  ArrowDownRight,
  ArrowUpRight,
  BadgeCheck,
  BarChart3,
  BriefcaseBusiness,
  Check,
  ChevronDown,
  CircleDollarSign,
  FileSearch,
  Gauge,
  Handshake,
  Layers3,
  LoaderCircle,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Target,
  TrendingUp,
  Users,
  X,
} from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const api = axios.create({ baseURL: API_URL, timeout: 30000 })
const MANAGER_STORAGE_KEY = 'leadassist.module3.manager-decisions'
const money = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
})

const readManagerDecisions = () => {
  try {
    return JSON.parse(localStorage.getItem(MANAGER_STORAGE_KEY) || '{}')
  } catch {
    return {}
  }
}

function MetricCard({ label, value, note, icon: Icon, tone }) {
  return (
    <article className="metric-card">
      <div className={`metric-icon ${tone}`}><Icon size={19} strokeWidth={2} /></div>
      <div className="metric-copy">
        <span className="metric-label">{label}</span>
        <strong>{value}</strong>
        <span className="metric-note">{note}</span>
      </div>
      <ArrowUpRight className="metric-arrow" size={17} />
    </article>
  )
}

function PriorityBadge({ priority }) {
  const tone = priority?.startsWith('High')
    ? 'high'
    : priority?.startsWith('Medium')
      ? 'medium'
      : 'low'
  return <span className={`priority-badge ${tone}`}><span />{priority || 'Unscored'}</span>
}

function LoadingPanel({ text = 'Loading lead intelligence…' }) {
  return <div className="loading-panel"><LoaderCircle className="spin" size={21} />{text}</div>
}

function App() {
  const [leads, setLeads] = useState([])
  const [metrics, setMetrics] = useState(null)
  const [selectedId, setSelectedId] = useState('')
  const [decision, setDecision] = useState(null)
  const [managerDecisions, setManagerDecisions] = useState(readManagerDecisions)
  const [managerNote, setManagerNote] = useState('')
  const [loadingLeads, setLoadingLeads] = useState(true)
  const [loadingDecision, setLoadingDecision] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')

  const selectedLead = useMemo(
    () => leads.find((lead) => lead.lead_id === selectedId) || null,
    [leads, selectedId],
  )

  const loadLeads = async () => {
    setLoadingLeads(true)
    setError('')
    try {
      const [leadResponse, metricResponse] = await Promise.all([
        api.get('/api/module3/sample-leads'),
        api.get('/api/module3/metrics'),
      ])
      setLeads(leadResponse.data.leads)
      setMetrics(metricResponse.data)
      setSelectedId((current) =>
        leadResponse.data.leads.some((lead) => lead.lead_id === current)
          ? current
          : leadResponse.data.leads[0]?.lead_id || '',
      )
    } catch (requestError) {
      const detail = requestError.response?.data?.detail
      setError(detail || `Could not connect to the LeadAssist API at ${API_URL}.`)
    } finally {
      setLoadingLeads(false)
    }
  }

  useEffect(() => {
    loadLeads()
  }, [])

  useEffect(() => {
    if (!selectedLead) {
      setDecision(null)
      return
    }
    let active = true
    const fetchDecision = async () => {
      setLoadingDecision(true)
      setError('')
      setDecision(null)
      try {
        const { data } = await api.post('/api/module3/decision', {
          lead_id: selectedLead.lead_id,
          client_id: selectedLead.client_id,
          estimated_cost_inr: selectedLead.estimated_cost_inr,
          expected_revenue_inr: selectedLead.expected_revenue_inr,
          ...selectedLead.input_factors,
        })
        if (active) setDecision(data)
      } catch (requestError) {
        if (active) {
          const detail = requestError.response?.data?.detail
          setError(detail || 'Could not calculate the selected lead decision.')
        }
      } finally {
        if (active) setLoadingDecision(false)
      }
    }
    fetchDecision()
    return () => { active = false }
  }, [selectedLead])

  const summary = useMemo(() => {
    const countByPriority = (name) => leads.filter((lead) => lead.priority === name).length
    const average = leads.length
      ? leads.reduce((total, lead) => total + lead.conversion_probability, 0) / leads.length
      : 0
    return {
      total: leads.length,
      high: countByPriority('High Priority'),
      medium: countByPriority('Medium Priority'),
      low: countByPriority('Low Priority'),
      average,
    }
  }, [leads])

  const filteredLeads = useMemo(() => {
    const query = search.trim().toLowerCase()
    return leads.filter((lead) =>
      !query
      || lead.lead_id.toLowerCase().includes(query)
      || lead.client_id.toLowerCase().includes(query),
    )
  }, [leads, search])

  const saveManagerDecision = (value) => {
    const entry = {
      decision: value,
      note: managerNote.trim(),
      updated_at: new Date().toISOString(),
    }
    const next = { ...managerDecisions, [selectedId]: entry }
    setManagerDecisions(next)
    localStorage.setItem(MANAGER_STORAGE_KEY, JSON.stringify(next))
  }

  const currentManagerDecision = managerDecisions[selectedId]
  const shap = decision?.explainability
  const chartData = shap?.contributions
    ?.slice(0, 9)
    .map((item) => ({
      feature: item.feature.replaceAll('_', ' '),
      value: Number(item.contribution.toFixed(5)),
    }))
    .reverse() || []

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" aria-label="LeadAssist home">
          <div className="brand-mark"><Layers3 size={21} /></div>
          <span>lead<span>assist</span></span>
        </a>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          <a className="nav-item active" href="#overview"><Gauge size={17} />Overview</a>
          <a className="nav-item" href="#leads"><Users size={17} />Lead pipeline</a>
          <a className="nav-item" href="#explainability"><Sparkles size={17} />AI insights</a>
        </nav>
        <div className="sidebar-bottom">
          <div className="side-status"><span className="status-dot" />Engine online</div>
          <p>AI decision support<br />Manager stays in control.</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb"><span>Lead management</span><span className="crumb-slash">/</span><strong>Decision engine</strong></div>
          <div className="topbar-actions">
            <span className="demo-pill"><span />Synthetic demo data</span>
            <button className="icon-button" onClick={loadLeads} aria-label="Refresh leads" title="Refresh data">
              <RefreshCw size={17} />
            </button>
            <div className="avatar">SA</div>
          </div>
        </header>

        <section className="page-heading" id="overview">
          <div>
            <div className="eyebrow"><Sparkles size={14} />MULTI-FACTOR DECISION INTELLIGENCE</div>
            <h1>Lead decision engine</h1>
            <p>Prioritize opportunities with conversion, profitability, and delivery risk in one view.</p>
          </div>
          <div className="heading-meta"><span className="live-dot" />Model active <span className="meta-divider" /> Random Forest</div>
        </section>

        {error && (
          <div className="error-banner" role="alert">
            <AlertCircle size={18} /><span>{error}</span>
            <button className="text-button" onClick={loadLeads}>Retry</button>
          </div>
        )}

        {loadingLeads ? <LoadingPanel text="Loading synthetic leads and model metrics…" /> : (
          <>
            <section className="metrics-grid" aria-label="Dashboard overview">
              <MetricCard label="Total leads" value={summary.total.toLocaleString()} note="In current pipeline" icon={BriefcaseBusiness} tone="violet" />
              <MetricCard label="High priority" value={summary.high.toLocaleString()} note="Ready for focused action" icon={Target} tone="green" />
              <MetricCard label="Medium priority" value={summary.medium.toLocaleString()} note="Keep opportunities warm" icon={Activity} tone="amber" />
              <MetricCard label="Low priority" value={summary.low.toLocaleString()} note="Review when capacity allows" icon={ShieldAlert} tone="rose" />
              <MetricCard label="Avg. conversion" value={`${summary.average.toFixed(1)}%`} note="Model probability · demo set" icon={TrendingUp} tone="blue" />
            </section>

            <section className="content-grid" id="leads">
              <article className="panel pipeline-panel">
                <div className="panel-header">
                  <div>
                    <div className="panel-kicker"><Users size={14} />PIPELINE</div>
                    <h2>Lead portfolio</h2>
                  </div>
                  <div className="table-actions">
                    <div className="search-box"><FileSearch size={15} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search leads" aria-label="Search leads" /></div>
                    <button className="filter-button" onClick={() => setSearch('')}>All leads <ChevronDown size={14} /></button>
                  </div>
                </div>
                <div className="table-wrap">
                  <table>
                    <thead><tr><th>LEAD / CLIENT</th><th>CONVERSION</th><th>PROFIT</th><th>RISK</th><th>DECISION</th><th>PRIORITY</th></tr></thead>
                    <tbody>
                      {filteredLeads.slice(0, 80).map((lead) => (
                        <tr key={lead.lead_id} className={selectedId === lead.lead_id ? 'selected-row' : ''} onClick={() => { setSelectedId(lead.lead_id); setManagerNote('') }} tabIndex={0} onKeyDown={(event) => { if (event.key === 'Enter') setSelectedId(lead.lead_id) }}>
                          <td><div className="lead-id">{lead.lead_id}</div><div className="client-id">{lead.client_id}</div></td>
                          <td><div className="probability-cell"><span className="probability-track"><i style={{ width: `${lead.conversion_probability}%` }} /></span><strong>{lead.conversion_probability.toFixed(1)}%</strong></div></td>
                          <td className={lead.expected_profit_inr < 0 ? 'negative-value' : 'positive-value'}>{money.format(lead.expected_profit_inr)}</td>
                          <td><span className={`risk-value ${lead.project_risk_score >= 70 ? 'risk-high' : ''}`}>{lead.project_risk_score.toFixed(0)}<small>/100</small></span></td>
                          <td><strong className="score-value">{lead.overall_decision_score.toFixed(1)}</strong><small className="score-denom">/100</small></td>
                          <td><PriorityBadge priority={lead.priority} /></td>
                        </tr>
                      ))}
                      {filteredLeads.length === 0 && <tr><td colSpan="6" className="empty-row">No leads match that search.</td></tr>}
                    </tbody>
                  </table>
                </div>
                <div className="table-footer"><span>Showing {Math.min(filteredLeads.length, 80)} of {filteredLeads.length} leads</span><span className="demo-footnote"><AlertCircle size={13} />Synthetic demo dataset</span></div>
              </article>

              <aside className="detail-column">
                <article className="panel detail-panel">
                  <div className="panel-header detail-header">
                    <div><div className="panel-kicker"><FileSearch size={14} />LEAD SNAPSHOT</div><h2>{selectedLead?.lead_id || 'Select a lead'}</h2></div>
                    {selectedLead && <PriorityBadge priority={selectedLead.priority} />}
                  </div>
                  {loadingDecision ? <LoadingPanel text="Scoring lead and explaining the model…" /> : decision ? (
                    <>
                      <div className="score-hero">
                        <div className="score-ring" style={{ '--score': `${decision.overall_decision_score * 3.6}deg` }}>
                          <div><strong>{decision.overall_decision_score.toFixed(0)}</strong><span>DECISION SCORE</span></div>
                        </div>
                        <div className="score-summary"><span>AI assessment</span><strong>{decision.priority}</strong><p>Weighted across six business factors.</p></div>
                      </div>
                      <div className="detail-stats">
                        <div><span><TrendingUp size={14} />Conversion</span><strong>{decision.conversion_probability.toFixed(1)}%</strong></div>
                        <div><span><CircleDollarSign size={14} />Expected profit</span><strong className={decision.expected_profit_inr < 0 ? 'negative-value' : ''}>{money.format(decision.expected_profit_inr)}</strong></div>
                        <div><span><BarChart3 size={14} />Profit margin</span><strong>{decision.profit_margin_pct.toFixed(1)}%</strong></div>
                        <div><span><ShieldAlert size={14} />Project risk</span><strong>{decision.project_risk_score}/100</strong></div>
                      </div>
                      <div className="factor-list">
                        <div className="factor-heading"><span>Business factors</span><span>Score</span></div>
                        <Factor label="Feasibility" value={decision.feasibility_score} icon={BadgeCheck} />
                        <Factor label="Client relationship" value={decision.input_factors.client_relationship_score} icon={Handshake} />
                        <Factor label="Business value" value={decision.business_value_score} icon={BriefcaseBusiness} />
                        <Factor label="Profitability" value={decision.profitability_score} icon={CircleDollarSign} />
                      </div>
                      <details className="all-factors" open>
                        <summary>Complete input profile <span>13 model inputs + finances</span></summary>
                        <div className="input-grid">
                          {Object.entries(decision.input_factors).map(([name, value]) => (
                            <div key={name}><span>{name.replaceAll('_', ' ')}</span><strong>{Number(value).toLocaleString('en-IN', { maximumFractionDigits: 2 })}</strong></div>
                          ))}
                          <div><span>estimated cost (inr)</span><strong>{money.format(decision.input_factors.estimated_cost_inr ?? selectedLead.estimated_cost_inr)}</strong></div>
                          <div><span>expected revenue (inr)</span><strong>{money.format(selectedLead.expected_revenue_inr)}</strong></div>
                        </div>
                      </details>
                    </>
                  ) : <div className="empty-detail">Choose a lead to see the AI decision.</div>}
                </article>

                <article className="panel recommendation-panel">
                  <div className="panel-kicker"><Sparkles size={14} />NEXT-BEST ACTION</div>
                  {decision ? (
                    <>
                      <div className="recommendation-title"><div className="recommendation-icon"><Target size={17} /></div><h3>{decision.recommendation.action}</h3></div>
                      <p>{decision.recommendation.reason}</p>
                      <div className="human-note"><BadgeCheck size={15} />AI recommendation — manager approval required</div>
                    </>
                  ) : <div className="empty-detail">Recommendation appears with the selected lead.</div>}
                </article>

                <article className="panel manager-panel">
                  <div className="manager-heading"><div><div className="panel-kicker"><Users size={14} />MANAGER REVIEW</div><h2>Your decision</h2></div>{currentManagerDecision && <span className="saved-label"><Check size={13} />Saved locally</span>}</div>
                  <p>Record your decision separately from the AI recommendation.</p>
                  <textarea value={managerNote} onChange={(event) => setManagerNote(event.target.value)} placeholder="Optional note for this lead…" aria-label="Manager decision note" />
                  <div className="decision-actions">
                    <button disabled={!selectedId} className={`manager-button approve ${currentManagerDecision?.decision === 'approve' ? 'chosen' : ''}`} onClick={() => saveManagerDecision('approve')}><Check size={15} />Approve</button>
                    <button disabled={!selectedId} className={`manager-button modify ${currentManagerDecision?.decision === 'modify' ? 'chosen' : ''}`} onClick={() => saveManagerDecision('modify')}><Activity size={15} />Modify</button>
                    <button disabled={!selectedId} className={`manager-button reject ${currentManagerDecision?.decision === 'reject' ? 'chosen' : ''}`} onClick={() => saveManagerDecision('reject')}><X size={15} />Reject</button>
                  </div>
                  {currentManagerDecision && <div className="manager-status">Manager decision: <strong>{currentManagerDecision.decision}</strong>{currentManagerDecision.note && <span> · {currentManagerDecision.note}</span>}</div>}
                </article>
              </aside>
            </section>

            <section className="explain-grid" id="explainability">
              <article className="panel explain-panel">
                <div className="panel-header">
                  <div><div className="panel-kicker"><Sparkles size={14} />EXPLAINABLE AI · SHAP</div><h2>What influenced this prediction?</h2></div>
                  <span className={`shap-status ${shap?.available ? 'available' : ''}`}><span />{shap?.available ? 'TreeExplainer active' : 'Explanation status'}</span>
                </div>
                {loadingDecision ? <LoadingPanel text="Calculating SHAP contributions…" /> : (
                  <>
                    <p className="explain-copy">{shap?.explanation || 'Select a lead to calculate its positive and negative SHAP contributions.'}</p>
                    {shap?.available && chartData.length > 0 ? (
                      <div className="chart-area">
                        <ResponsiveContainer width="100%" height={260}>
                          <BarChart data={chartData} layout="vertical" margin={{ left: 12, right: 24, top: 4, bottom: 4 }}>
                            <CartesianGrid stroke="#eef1f6" horizontal={false} />
                            <XAxis type="number" tick={{ fill: '#8a94a6', fontSize: 11 }} axisLine={false} tickLine={false} />
                            <YAxis dataKey="feature" type="category" width={142} tick={{ fill: '#5e687b', fontSize: 11 }} axisLine={false} tickLine={false} />
                            <ReferenceLine x={0} stroke="#98a2b3" />
                            <Tooltip formatter={(value) => [Number(value).toFixed(5), 'SHAP contribution']} cursor={{ fill: '#f5f7fb' }} />
                            <Bar dataKey="value" radius={[0, 5, 5, 0]} barSize={15}>
                              {chartData.map((item) => <Cell key={item.feature} fill={item.value >= 0 ? '#3d9b78' : '#e47373'} />)}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    ) : shap && !shap.available ? <div className="shap-fallback"><AlertCircle size={16} /><span>{shap.explanation}{shap.error ? ` (${shap.error})` : ''}</span></div> : null}
                    <div className="influence-lists">
                      <InfluenceList title="Positive influence" items={shap?.positive_factors || []} positive />
                      <InfluenceList title="Negative influence" items={shap?.negative_factors || []} />
                    </div>
                    <div className="shap-footnote">SHAP explains the model output for converted = 1. Contributions are model explanations, not causal effects.</div>
                  </>
                )}
              </article>

              <article className="panel model-panel">
                <div className="panel-kicker"><Activity size={14} />MODEL PERFORMANCE</div>
                <h2>Evaluation snapshot</h2>
                <p>Holdout evaluation from the supplied synthetic dataset.</p>
                <div className="model-score"><strong>{metrics ? `${(metrics.roc_auc * 100).toFixed(1)}%` : '—'}</strong><span>ROC–AUC</span></div>
                <div className="model-bars">
                  <ModelMetric label="Accuracy" value={metrics?.accuracy} />
                  <ModelMetric label="Precision" value={metrics?.precision} />
                  <ModelMetric label="Recall" value={metrics?.recall} />
                  <ModelMetric label="F1 score" value={metrics?.f1_score} />
                </div>
                <div className="model-warning"><AlertCircle size={15} />Synthetic-data metrics do not represent real-world performance.</div>
              </article>
            </section>
          </>
        )}
        <footer className="page-footer"><span>LeadAssist decision intelligence</span><span>Recommendations support — not replace — manager judgment.</span></footer>
      </main>
    </div>
  )
}

function Factor({ label, value = 0, icon: Icon }) {
  return <div className="factor-row"><span><Icon size={14} />{label}</span><div className="factor-progress"><i style={{ width: `${Math.min(100, Math.max(0, value))}%` }} /></div><strong>{Number(value).toFixed(0)}</strong></div>
}

function InfluenceList({ title, items, positive = false }) {
  const Icon = positive ? ArrowUpRight : ArrowDownRight
  return (
    <div className="influence-list">
      <h3 className={positive ? 'positive-heading' : 'negative-heading'}><Icon size={15} />{title}</h3>
      {items.length ? items.slice(0, 5).map((item) => (
        <div className="influence-item" key={item.feature}>
          <span>{item.feature.replaceAll('_', ' ')}</span>
          <strong className={positive ? 'positive-value' : 'negative-value'}>{item.contribution > 0 ? '+' : ''}{item.contribution.toFixed(4)}</strong>
        </div>
      )) : <div className="influence-empty">No factors in this direction.</div>}
    </div>
  )
}

function ModelMetric({ label, value }) {
  const percent = Number(value || 0) * 100
  return <div className="model-metric"><div><span>{label}</span><strong>{value == null ? '—' : `${percent.toFixed(1)}%`}</strong></div><div className="model-track"><i style={{ width: `${percent}%` }} /></div></div>
}

export default App
