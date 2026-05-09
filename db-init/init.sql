CREATE TABLE predictions (

    id INT AUTO_INCREMENT PRIMARY KEY,

    session_id VARCHAR(255),

    username VARCHAR(255),

    image_hash VARCHAR(255) UNIQUE,

    prediction INT,

    device_used VARCHAR(255)
);

CREATE INDEX idx_hash
ON predictions(image_hash);