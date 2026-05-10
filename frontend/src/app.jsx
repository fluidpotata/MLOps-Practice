import { useState } from 'react'

const API_BASE = 'http://localhost:8000'

export default function App() {

  const [username, setUsername] = useState('')

  const [registered, setRegistered] = useState(false)

  const [file, setFile] = useState(null)

  const [preview, setPreview] = useState(null)

  const [loading, setLoading] = useState(false)

  const [result, setResult] = useState(null)

  const register = async () => {

    if (!username) {
      alert('Username required')
      return
    }

    const formData = new FormData()

    formData.append('username', username)

    const response = await fetch(
      `${API_BASE}/register`,
      {
        method: 'POST',
        body: formData,
        credentials: 'include'
      }
    )

    const data = await response.json()

    if (response.ok) {
      setRegistered(true)
      alert(`Registered as ${data.username}`)
    }
    else {
      alert('Registration failed')
    }
  }

  const predict = async () => {

    if (!file) {
      alert('Select an image first')
      return
    }

    setLoading(true)

    setResult(null)

    const formData = new FormData()

    formData.append('file', file)

    try {

      const response = await fetch(
        `${API_BASE}/predict`,
        {
          method: 'POST',
          body: formData,
          credentials: 'include'
        }
      )

      const data = await response.json()

      setResult(data)
    }
    catch (err) {
      console.error(err)
      alert('Prediction failed')
    }

    setLoading(false)
  }

  const handleFile = (e) => {

    const selected = e.target.files[0]

    if (!selected) {
      return
    }

    setFile(selected)

    setPreview(URL.createObjectURL(selected))
  }

  return (
    <div className="container">
      <div className="card">

        <h1>MNIST GPU Predictor</h1>

        {!registered && (
          <>
            <input
              type="text"
              placeholder="Enter username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />

            <button onClick={register}>
              Register
            </button>
          </>
        )}

        {registered && (
          <>
            <p>
              Logged in as:
              {' '}
              <strong>{username}</strong>
            </p>

            <input
              type="file"
              accept="image/*"
              onChange={handleFile}
            />

            {preview && (
              <img
                src={preview}
                alt="preview"
                className="preview"
              />
            )}

            <button
              onClick={predict}
              disabled={loading}
            >
              {loading ? 'Predicting...' : 'Predict'}
            </button>
          </>
        )}

        {result && (
          <div className="result">

            <p>
              <strong>Prediction:</strong>
              {' '}
              {result.prediction}
            </p>

            <p>
              <strong>Cached:</strong>
              {' '}
              {String(result.cached)}
            </p>

            <p>
              <strong>Device:</strong>
              {' '}
              {result.device_used}
            </p>

            <p>
              <strong>User:</strong>
              {' '}
              {result.username}
            </p>

          </div>
        )}

      </div>
    </div>
  )
}