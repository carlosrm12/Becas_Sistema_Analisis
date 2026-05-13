import React, { useState, useEffect } from "react";
import { periodAPI, syncAPI } from "../api";
import "./Dashboard.css";
import { FiAlertCircle, FiCheckCircle, FiClock } from "react-icons/fi";

function Dashboard({ currentPeriod }) {
  const [stats, setStats] = useState(null);
  const [periods, setPeriods] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [currentPeriod]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [periodsRes] = await Promise.all([periodAPI.listPeriods()]);

      setPeriods(periodsRes.data);

      if (currentPeriod) {
        const statsRes = await syncAPI.getSyncStats(currentPeriod.id);
        setStats(statsRes.data);
      }
    } catch (error) {
      console.error("Error cargando datos:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="dashboard loading">Cargando...</div>;
  }

  return (
    <div className="dashboard">
      <div className="dashboard-grid">
        {/* Welcome Section */}
        <section className="welcome-section">
          <h2>Bienvenido al SAIB</h2>
          <p>
            Sistema de Análisis de Impacto de Becas - Una plataforma inteligente
            para evaluar el impacto de las políticas de becas en las
            instituciones de educación superior ecuatorianas.
          </p>
          {!currentPeriod && (
            <p className="cta">
              👉 Comienza creando un nuevo período en la sección de "Crear
              Período"
            </p>
          )}
        </section>

        {/* Stats Section */}
        {currentPeriod && stats && (
          <section className="stats-section">
            <h3>Estadísticas del Período: {currentPeriod.period_name}</h3>
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon success">
                  <FiCheckCircle size={24} />
                </div>
                <div className="stat-content">
                  <p className="stat-label">Respuestas Validadas</p>
                  <p className="stat-value">{stats.validated_responses}</p>
                  <p className="stat-detail">
                    de {stats.total_responses} total
                  </p>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon warning">
                  <FiAlertCircle size={24} />
                </div>
                <div className="stat-content">
                  <p className="stat-label">Duplicados Detectados</p>
                  <p className="stat-value">{stats.duplicates_detected}</p>
                  <p className="stat-detail">Automáticamente omitidos</p>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon info">
                  <FiClock size={24} />
                </div>
                <div className="stat-content">
                  <p className="stat-label">Excepciones Pendientes</p>
                  <p className="stat-value">{stats.pending_exceptions}</p>
                  <p className="stat-detail">Revisar en Sincronizar</p>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon primary">
                  <span>%</span>
                </div>
                <div className="stat-content">
                  <p className="stat-label">Tasa de Validación</p>
                  <p className="stat-value">{stats.validation_rate}</p>
                  <p className="stat-detail">Respuestas válidas</p>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Periods Section */}
        <section className="periods-section">
          <h3>Períodos Disponibles</h3>
          {periods.length === 0 ? (
            <p className="empty-message">No hay períodos creados aún</p>
          ) : (
            <ul className="periods-list">
              {periods.map((period) => (
                <li key={period.id} className="period-item">
                  <div className="period-info">
                    <p className="period-name">{period.period_name}</p>
                    <p className="period-semester">
                      {period.academic_semester}
                    </p>
                  </div>
                  <span
                    className={`period-status ${period.is_active ? "active" : "inactive"}`}
                  >
                    {period.is_active ? "Activo" : "Inactivo"}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Info Section */}
        <section className="info-section">
          <h3>Acerca del SAIB</h3>
          <div className="info-content">
            <div className="info-item">
              <h4>🔒 LOPDP Compliant</h4>
              <p>
                Protección de datos desde el diseño. Cumple con la Ley Orgánica
                de Protección de Datos Personales de Ecuador.
              </p>
            </div>
            <div className="info-item">
              <h4>📊 CACES Ready</h4>
              <p>
                Reportes estructurados para acreditación. Evidencia empírica
                para auditorías del Consejo de Aseguramiento de Calidad.
              </p>
            </div>
            <div className="info-item">
              <h4>🏠 Local & Seguro</h4>
              <p>
                Arquitectura descentralizada. Opera localmente sin conexiones
                externas, maximizando seguridad.
              </p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

export default Dashboard;
