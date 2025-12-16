import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Navbar.css'

function Navbar() {
  const { user, logout } = useAuth()
  const location = useLocation()

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          Рекламное Агентство
        </Link>
        <div className="navbar-links">
          <Link
            to="/clients"
            className={location.pathname === '/clients' ? 'active' : ''}
          >
            Клиенты
          </Link>
          <Link
            to="/datasets"
            className={location.pathname === '/datasets' ? 'active' : ''}
          >
            Датасеты
          </Link>
          <Link
            to="/clustering"
            className={location.pathname === '/clustering' ? 'active' : ''}
          >
            Кластеризация
          </Link>
          <Link
            to="/classification"
            className={location.pathname === '/classification' ? 'active' : ''}
          >
            Классификация
          </Link>
          <span className="navbar-user">{user?.username}</span>
          <button onClick={logout} className="navbar-logout">
            Выйти
          </button>
        </div>
      </div>
    </nav>
  )
}

export default Navbar

