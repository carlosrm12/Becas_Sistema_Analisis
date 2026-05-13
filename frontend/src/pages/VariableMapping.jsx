import React, { useState, useEffect } from "react";
import { variablesAPI } from "../api";
import "./VariableMapping.css";
import { FiPlus, FiTrash2, FiEdit2 } from "react-icons/fi";

function VariableMapping({ period }) {
  const [variables, setVariables] = useState([]);
  const [count, setCount] = useState(null);
  const [formData, setFormData] = useState({
    external_question_text: "",
    internal_metric_name: "",
    variable_type: "likert",
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (period) {
      loadVariables();
    }
  }, [period]);

  const loadVariables = async () => {
    try {
      const [varsRes, countRes] = await Promise.all([
        variablesAPI.getVariables(period.id),
        variablesAPI.getVariablesCount(period.id),
      ]);
      setVariables(varsRes.data);
      setCount(countRes.data);
    } catch (error) {
      console.error("Error cargando variables:", error);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await variablesAPI.createVariable({
        period_id: period.id,
        ...formData,
      });
      setVariables([...variables, res.data]);
      setFormData({
        external_question_text: "",
        internal_metric_name: "",
        variable_type: "likert",
      });
      alert("Variable mapeada exitosamente");
      loadVariables();
    } catch (error) {
      alert("Error creando mapeo: " + error.response?.data?.detail);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (variableId) => {
    if (window.confirm("¿Eliminar este mapeo?")) {
      try {
        await variablesAPI.deleteVariable(variableId);
        setVariables(variables.filter((v) => v.id !== variableId));
        alert("Mapeo eliminado");
        loadVariables();
      } catch (error) {
        alert("Error eliminando mapeo");
      }
    }
  };

  if (!period) {
    return (
      <div className="variable-mapping empty">
        Selecciona un período primero
      </div>
    );
  }

  return (
    <div className="variable-mapping">
      <h2>Diccionario de Variables - {period.period_name}</h2>

      {/* Form Section */}
      <div className="mapping-form-section">
        <h3>Crear Nuevo Mapeo</h3>
        <form className="mapping-form" onSubmit={handleCreate}>
          <div className="form-group">
            <label>Pregunta Externa (del formulario)</label>
            <textarea
              value={formData.external_question_text}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  external_question_text: e.target.value,
                })
              }
              placeholder="ej: ¿La ayuda económica facilitó tu transporte?"
              required
            ></textarea>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Métrica Interna</label>
              <input
                type="text"
                value={formData.internal_metric_name}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    internal_metric_name: e.target.value,
                  })
                }
                placeholder="ej: Impacto_Movilidad"
                required
              />
            </div>

            <div className="form-group">
              <label>Tipo de Variable</label>
              <select
                value={formData.variable_type}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    variable_type: e.target.value,
                  })
                }
              >
                <option value="likert">Likert (1-5)</option>
                <option value="text">Texto Abierto</option>
                <option value="multiple_choice">Opción Múltiple</option>
                <option value="numeric">Numérico</option>
                <option value="boolean">Sí/No</option>
              </select>
            </div>
          </div>

          <button type="submit" disabled={loading} className="btn-primary">
            <FiPlus size={18} /> {loading ? "Creando..." : "Crear Mapeo"}
          </button>
        </form>
      </div>

      {/* Stats */}
      {count && (
        <div className="mapping-stats">
          <div className="stat">
            <p className="label">Total Variables</p>
            <p className="value">{count.total_variables}</p>
          </div>
          <div className="stat">
            <p className="label">Mapeadas</p>
            <p className="value">{count.mapped_variables}</p>
          </div>
          <div className="stat">
            <p className="label">Completitud</p>
            <p className="value">{count.mapping_completion}</p>
          </div>
        </div>
      )}

      {/* Variables Table */}
      <div className="variables-list-section">
        <h3>Variables Mapeadas</h3>
        {variables.length === 0 ? (
          <p className="empty">No hay variables mapeadas aún</p>
        ) : (
          <table className="variables-table">
            <thead>
              <tr>
                <th>Pregunta Externa</th>
                <th>Métrica Interna</th>
                <th>Tipo</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {variables.map((variable) => (
                <tr key={variable.id}>
                  <td>{variable.external_question_text}</td>
                  <td>
                    <code>{variable.internal_metric_name}</code>
                  </td>
                  <td>
                    <span className="type-badge">{variable.variable_type}</span>
                  </td>
                  <td>
                    <span
                      className={`status ${variable.is_mapped ? "mapped" : "unmapped"}`}
                    >
                      {variable.is_mapped ? "✓ Mapeada" : "○ No mapeada"}
                    </span>
                  </td>
                  <td>
                    <button
                      className="btn-delete"
                      onClick={() => handleDelete(variable.id)}
                      title="Eliminar"
                    >
                      <FiTrash2 size={16} />
                    </button>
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

export default VariableMapping;
