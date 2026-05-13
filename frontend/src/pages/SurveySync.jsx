import React, { useState, useEffect } from "react";
import { syncAPI } from "../api";
import "./SurveySync.css";
import { FiUpload, FiAlertTriangle, FiCheck } from "react-icons/fi";

function SurveySync({ period }) {
  const [stats, setStats] = useState(null);
  const [exceptions, setExceptions] = useState([]);
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (period) {
      loadData();
    }
  }, [period]);

  const loadData = async () => {
    try {
      const [statsRes, excRes] = await Promise.all([
        syncAPI.getSyncStats(period.id),
        syncAPI.getExceptions(period.id),
      ]);
      setStats(statsRes.data);
      setExceptions(excRes.data);
    } catch (error) {
      console.error("Error cargando datos:", error);
    }
  };

  const handleSync = async () => {
    if (!file) {
      alert("Selecciona un archivo");
      return;
    }

    setLoading(true);
    try {
      const res = await syncAPI.uploadResponses(period.id, file);
      alert(
        `Sincronización completada:\n${res.data.new_records} nuevos registros\n${res.data.duplicates_found} duplicados`,
      );
      setFile(null);
      loadData();
    } catch (error) {
      alert("Error sincronizando: " + error.response?.data?.detail);
    } finally {
      setLoading(false);
    }
  };

  const handleResolveException = async (exceptionId) => {
    try {
      await syncAPI.resolveException(
        exceptionId,
        true,
        "Resuelto por administrador",
      );
      alert("Excepción marcada como resuelta");
      loadData();
    } catch (error) {
      alert("Error resolviendo excepción");
    }
  };

  if (!period) {
    return (
      <div className="survey-sync empty">Selecciona un período primero</div>
    );
  }

  return (
    <div className="survey-sync">
      <h2>Sincronizar Respuestas - {period.period_name}</h2>

      {/* Upload Section */}
      <div className="sync-upload-section">
        <h3>Cargar Respuestas de Encuestas</h3>
        <p className="help">
          Exporta el archivo CSV desde Google Forms o Microsoft Forms
        </p>

        <div className="upload-area">
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => setFile(e.target.files[0])}
            id="sync-file-input"
          />
          <label htmlFor="sync-file-input" className="upload-label">
            <FiUpload size={28} />
            <span>Selecciona archivo de respuestas</span>
          </label>
          {file && <p className="file-name">📄 {file.name}</p>}
          <button
            onClick={handleSync}
            disabled={loading || !file}
            className="btn-sync"
          >
            {loading ? "Sincronizando..." : "Sincronizar Ahora"}
          </button>
        </div>
      </div>

      {/* Stats */}
      {stats && (
        <div className="sync-stats">
          <div className="stat-item success">
            <FiCheck size={24} />
            <div>
              <p className="label">Respuestas Validadas</p>
              <p className="value">
                {stats.validated_responses} / {stats.total_responses}
              </p>
            </div>
          </div>

          <div className="stat-item warning">
            <FiAlertTriangle size={24} />
            <div>
              <p className="label">Duplicados</p>
              <p className="value">{stats.duplicates_detected}</p>
            </div>
          </div>

          <div className="stat-item info">
            <span className="percent">%</span>
            <div>
              <p className="label">Tasa de Validación</p>
              <p className="value">{stats.validation_rate}</p>
            </div>
          </div>

          <div className="stat-item pending">
            <span className="count">{stats.pending_exceptions}</span>
            <div>
              <p className="label">Excepciones Pendientes</p>
              <p className="value">Revisar abajo</p>
            </div>
          </div>
        </div>
      )}

      {/* Exceptions */}
      <div className="exceptions-section">
        <h3>Bandeja de Excepciones</h3>
        <p className="help">Anomalías detectadas durante la sincronización</p>

        {exceptions.length === 0 ? (
          <p className="empty">✓ No hay excepciones pendientes</p>
        ) : (
          <table className="exceptions-table">
            <thead>
              <tr>
                <th>Tipo de Error</th>
                <th>Descripción</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {exceptions.slice(0, 20).map((exc) => (
                <tr key={exc.id} className={exc.is_resolved ? "resolved" : ""}>
                  <td>
                    <span className="error-type">{exc.exception_type}</span>
                  </td>
                  <td>{exc.description}</td>
                  <td>
                    <span
                      className={`badge ${exc.is_resolved ? "resolved" : "pending"}`}
                    >
                      {exc.is_resolved ? "Resuelto" : "Pendiente"}
                    </span>
                  </td>
                  <td>
                    {!exc.is_resolved && (
                      <button
                        className="btn-resolve"
                        onClick={() => handleResolveException(exc.id)}
                      >
                        Marcar como Resuelto
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default SurveySync;
