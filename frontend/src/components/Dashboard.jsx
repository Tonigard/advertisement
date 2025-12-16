import React from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import Navbar from './Navbar'
import './Dashboard.css'

function Dashboard() {
  const { user } = useAuth()

  return (
    <div>
      <Navbar />
      <div className="container">
        <h1>Панель управления</h1>
        <div className="dashboard-grid">
          <div className="dashboard-card">
            <h2>Клиенты</h2>
            <p>Управление информацией о клиентах</p>
            <Link to="/clients" className="button">
              Перейти
            </Link>
          </div>
          <div className="dashboard-card">
            <h2>Датасеты</h2>
            <p>Управление датасетами клиентов</p>
            <Link to="/datasets" className="button">
              Перейти
            </Link>
          </div>
          <div className="dashboard-card">
            <h2>Кластеризация</h2>
            <p>Кластеризация пользователей для выявления интересов</p>
            <Link to="/clustering" className="button">
              Перейти
            </Link>
          </div>
          <div className="dashboard-card">
            <h2>Классификация</h2>
            <p>Создание модели сегментации клиентов</p>
            <Link to="/classification" className="button">
              Перейти
            </Link>
          </div>
        </div>
        <div className="user-info">
          <p>Вы вошли как: <strong>{user?.username}</strong> ({user?.role === 'admin' ? 'Администратор' : 'Аналитик'})</p>
        </div>
      </div>
    </div>
  )
}

export default Dashboard

