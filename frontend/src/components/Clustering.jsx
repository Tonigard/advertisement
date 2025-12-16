import React, { useState, useEffect } from 'react'
import api from '../services/api'
import Navbar from './Navbar'
import './Clustering.css'

function Clustering() {
  const [datasets, setDatasets] = useState([])
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [formData, setFormData] = useState({
    client_id: '',
    dataset_id: '',
    experiment_name: '',
    n_clusters: ''
  })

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

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setResults(null)

    try {
      const requestData = {
        client_id: parseInt(formData.client_id),
        dataset_id: parseInt(formData.dataset_id),
        experiment_name: formData.experiment_name,
        n_clusters: formData.n_clusters ? parseInt(formData.n_clusters) : null
      }

      const response = await api.post('/clustering/', requestData)
      setResults(response.data)
    } catch (error) {
      console.error('Ошибка кластеризации:', error)
      alert('Ошибка выполнения кластеризации: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const selectedDataset = datasets.find(
    d => d.client_id === parseInt(formData.client_id) && 
         d.dataset_id === parseInt(formData.dataset_id)
  )

  return (
    <div>
      <Navbar />
      <div className="container">
        <h1>Кластеризация пользователей</h1>

        <div className="card">
          <h2>Параметры кластеризации</h2>
          <form onSubmit={handleSubmit}>
            <label className="label">Клиент</label>
            <select
              className="input"
              value={formData.client_id}
              onChange={(e) => setFormData({...formData, client_id: e.target.value, dataset_id: ''})}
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
              onChange={(e) => setFormData({...formData, dataset_id: e.target.value})}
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

            <label className="label">Количество кластеров (необязательно, будет определено автоматически)</label>
            <input
              type="number"
              className="input"
              value={formData.n_clusters}
              onChange={(e) => setFormData({...formData, n_clusters: e.target.value})}
              min="2"
            />

            <button type="submit" className="button" disabled={loading}>
              {loading ? 'Выполнение...' : 'Выполнить кластеризацию'}
            </button>
          </form>
        </div>

        {results && (
          <div className="card">
            <h2>Результаты кластеризации</h2>
            <div className="metrics">
              <div className="metric">
                <span className="metric-label">Эксперимент:</span>
                <span className="metric-value">{results.experiment}</span>
              </div>
              <div className="metric">
                <span className="metric-label">Silhouette Score:</span>
                <span className="metric-value">{results.metrics.silhouette.toFixed(4)}</span>
              </div>
              <div className="metric">
                <span className="metric-label">Davies-Bouldin Index:</span>
                <span className="metric-value">{results.metrics.davies_bouldin.toFixed(4)}</span>
              </div>
              <div className="metric">
                <span className="metric-label">Количество кластеров:</span>
                <span className="metric-value">{results.visualization_data.n_clusters}</span>
              </div>
            </div>

            {results.visualization_data.image && (
              <div className="visualization">
                <h3>Визуализация</h3>
                <img 
                  src={results.visualization_data.image} 
                  alt="Кластеризация"
                  className="visualization-image"
                />
              </div>
            )}

            {results.visualization_data.cluster_distribution && (
              <div className="cluster-distribution">
                <h3>Распределение по кластерам</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Кластер</th>
                      <th>Количество объектов</th>
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(results.visualization_data.cluster_distribution).map(([cluster, count]) => (
                      <tr key={cluster}>
                        <td>{cluster}</td>
                        <td>{count}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default Clustering

