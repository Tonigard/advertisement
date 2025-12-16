import React, { useState, useEffect } from 'react'
import api from '../services/api'
import Navbar from './Navbar'
import './Classification.css'

function Classification() {
  const [datasets, setDatasets] = useState([])
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [formData, setFormData] = useState({
    client_id: '',
    dataset_id: '',
    experiment_name: '',
    target_column: ''
  })
  const [availableColumns, setAvailableColumns] = useState([])

  useEffect(() => {
    fetchDatasets()
  }, [])

  const fetchDatasets = async () => {
    try {
      const response = await api.get('/datasets/')
      setDatasets(response.data)
    } catch (error) {
      console.error('Ошибка загрузки датасетов:', error)
    }
  }

  const handleDatasetChange = (clientId, datasetId) => {
    const dataset = datasets.find(
      d => d.client_id === parseInt(clientId) && d.dataset_id === parseInt(datasetId)
    )
    if (dataset && dataset.dataset) {
      if (Array.isArray(dataset.dataset) && dataset.dataset.length > 0) {
        setAvailableColumns(Object.keys(dataset.dataset[0]))
      } else if (typeof dataset.dataset === 'object') {
        setAvailableColumns(Object.keys(dataset.dataset))
      }
    } else {
      setAvailableColumns([])
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setResults(null)

    try {
      const requestData = {
        client_id: parseInt(formData.client_id),
        dataset_id: parseInt(formData.dataset_id),
        experiment_name: formData.experiment_name,
        target_column: formData.target_column
      }

      const response = await api.post('/classification/', requestData)
      setResults(response.data)
    } catch (error) {
      console.error('Ошибка классификации:', error)
      alert('Ошибка выполнения классификации: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <Navbar />
      <div className="container">
        <h1>Классификация и сегментация клиентов</h1>

        <div className="card">
          <h2>Параметры классификации</h2>
          <form onSubmit={handleSubmit}>
            <label className="label">Клиент</label>
            <select
              className="input"
              value={formData.client_id}
              onChange={(e) => {
                setFormData({...formData, client_id: e.target.value, dataset_id: '', target_column: ''})
                setAvailableColumns([])
              }}
              required
            >
              <option value="">Выберите клиента</option>
              {Array.from(new Set(datasets.map(d => d.client_id))).map(clientId => (
                <option key={clientId} value={clientId}>Клиент #{clientId}</option>
              ))}
            </select>

            <label className="label">Датасет</label>
            <select
              className="input"
              value={formData.dataset_id}
              onChange={(e) => {
                setFormData({...formData, dataset_id: e.target.value, target_column: ''})
                handleDatasetChange(formData.client_id, e.target.value)
              }}
              required
              disabled={!formData.client_id}
            >
              <option value="">Выберите датасет</option>
              {datasets
                .filter(d => d.client_id === parseInt(formData.client_id))
                .map(dataset => (
                  <option key={dataset.dataset_id} value={dataset.dataset_id}>
                    Датасет #{dataset.dataset_id} ({Array.isArray(dataset.dataset) ? dataset.dataset.length : Object.keys(dataset.dataset).length} записей)
                  </option>
                ))}
            </select>

            <label className="label">Название эксперимента</label>
            <input
              type="text"
              className="input"
              value={formData.experiment_name}
              onChange={(e) => setFormData({...formData, experiment_name: e.target.value})}
              required
            />

            <label className="label">Целевая колонка (интересы)</label>
            <select
              className="input"
              value={formData.target_column}
              onChange={(e) => setFormData({...formData, target_column: e.target.value})}
              required
              disabled={!formData.dataset_id || availableColumns.length === 0}
            >
              <option value="">Выберите колонку</option>
              {availableColumns.map(col => (
                <option key={col} value={col}>{col}</option>
              ))}
            </select>

            <button type="submit" className="button" disabled={loading}>
              {loading ? 'Выполнение...' : 'Выполнить классификацию'}
            </button>
          </form>
        </div>

        {results && (
          <div className="card">
            <h2>Результаты классификации</h2>
            <div className="metrics">
              <div className="metric">
                <span className="metric-label">Эксперимент:</span>
                <span className="metric-value">{results.experiment}</span>
              </div>
              <div className="metric">
                <span className="metric-label">F1 Score:</span>
                <span className="metric-value">{results.metrics.f1.toFixed(4)}</span>
              </div>
              <div className="metric">
                <span className="metric-label">ROC AUC:</span>
                <span className="metric-value">{results.metrics.roc_auc.toFixed(4)}</span>
              </div>
            </div>

            <div className="predictions-section">
              <h3>Предсказания (первые 20 записей)</h3>
              <div className="predictions-table-container">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Индекс</th>
                      <th>Предсказанный класс</th>
                      <th>Уверенность</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.predictions.slice(0, 20).map((pred, idx) => (
                      <tr key={idx}>
                        <td>{pred.index}</td>
                        <td>{pred.predicted_class}</td>
                        <td>{(pred.confidence * 100).toFixed(2)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {results.predictions.length > 20 && (
                <p className="predictions-note">
                  Показано 20 из {results.predictions.length} записей
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Classification

