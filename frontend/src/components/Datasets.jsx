import React, { useState, useEffect } from 'react'
import api from '../services/api'
import Navbar from './Navbar'
import './Datasets.css'

function Datasets() {
  const [datasets, setDatasets] = useState([])
  const [clients, setClients] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [selectedClientId, setSelectedClientId] = useState('')
  const [datasetJson, setDatasetJson] = useState('')

  useEffect(() => {
    fetchClients()
    fetchDatasets()
  }, [])

  const fetchClients = async () => {
    try {
      const response = await api.get('/clients/')
      setClients(response.data)
    } catch (error) {
      console.error('Ошибка загрузки клиентов:', error)
    }
  }

  const fetchDatasets = async () => {
    try {
      const response = await api.get('/datasets/')
      setDatasets(response.data)
    } catch (error) {
      console.error('Ошибка загрузки датасетов:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const dataset = JSON.parse(datasetJson)
      await api.post('/datasets/', {
        client_id: parseInt(selectedClientId),
        dataset: dataset
      })
      setSelectedClientId('')
      setDatasetJson('')
      setShowForm(false)
      fetchDatasets()
    } catch (error) {
      console.error('Ошибка создания датасета:', error)
      alert('Ошибка создания датасета. Проверьте формат JSON.')
    }
  }

  if (loading) {
    return (
      <div>
        <Navbar />
        <div className="container">Загрузка...</div>
      </div>
    )
  }

  return (
    <div>
      <Navbar />
      <div className="container">
        <div className="page-header">
          <h1>Датасеты</h1>
          <button className="button" onClick={() => setShowForm(!showForm)}>
            {showForm ? 'Отмена' : 'Добавить датасет'}
          </button>
        </div>

        {showForm && (
          <div className="card">
            <h2>Новый датасет</h2>
            <form onSubmit={handleSubmit}>
              <label className="label">Клиент</label>
              <select
                className="input"
                value={selectedClientId}
                onChange={(e) => setSelectedClientId(e.target.value)}
                required
              >
                <option value="">Выберите клиента</option>
                {clients.map((client) => (
                  <option key={client.client_id} value={client.client_id}>
                    Клиент #{client.client_id} - {client.description || 'Без описания'}
                  </option>
                ))}
              </select>
              <label className="label">Данные (JSON формат)</label>
              <textarea
                className="input"
                value={datasetJson}
                onChange={(e) => setDatasetJson(e.target.value)}
                rows="10"
                placeholder='[{"feature1": 1, "feature2": 2, "interest": "sports"}, ...]'
                required
              />
              <button type="submit" className="button">
                Создать
              </button>
            </form>
          </div>
        )}

        <div className="card">
          <table className="table">
            <thead>
              <tr>
                <th>Клиент ID</th>
                <th>Датасет ID</th>
                <th>Дата загрузки</th>
                <th>Размер данных</th>
              </tr>
            </thead>
            <tbody>
              {datasets.map((dataset) => (
                <tr key={`${dataset.client_id}-${dataset.dataset_id}`}>
                  <td>{dataset.client_id}</td>
                  <td>{dataset.dataset_id}</td>
                  <td>{new Date(dataset.time_upload).toLocaleString('ru-RU')}</td>
                  <td>{Array.isArray(dataset.dataset) ? dataset.dataset.length : Object.keys(dataset.dataset).length} записей</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Datasets

