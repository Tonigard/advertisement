import React, { useState, useEffect } from 'react'
import api from '../services/api'
import Navbar from './Navbar'
import './Clients.css'

function Clients() {
  const [clients, setClients] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [description, setDescription] = useState('')

  useEffect(() => {
    fetchClients()
  }, [])

  const fetchClients = async () => {
    try {
      const response = await api.get('/clients/')
      setClients(response.data)
    } catch (error) {
      console.error('Ошибка загрузки клиентов:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/clients/', { description })
      setDescription('')
      setShowForm(false)
      fetchClients()
    } catch (error) {
      console.error('Ошибка создания клиента:', error)
      alert('Ошибка создания клиента')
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
          <h1>Клиенты</h1>
          <button className="button" onClick={() => setShowForm(!showForm)}>
            {showForm ? 'Отмена' : 'Добавить клиента'}
          </button>
        </div>

        {showForm && (
          <div className="card">
            <h2>Новый клиент</h2>
            <form onSubmit={handleSubmit}>
              <label className="label">Описание</label>
              <textarea
                className="input"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows="4"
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
                <th>ID</th>
                <th>Дата регистрации</th>
                <th>Описание</th>
              </tr>
            </thead>
            <tbody>
              {clients.map((client) => (
                <tr key={client.client_id}>
                  <td>{client.client_id}</td>
                  <td>{new Date(client.registered).toLocaleString('ru-RU')}</td>
                  <td>{client.description || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Clients

