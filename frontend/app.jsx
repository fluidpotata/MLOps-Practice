import { useState } from 'react'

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