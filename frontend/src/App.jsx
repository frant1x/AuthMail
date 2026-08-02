import { useState } from "react";
import { Container, Card, Form, Button, Alert, Spinner } from "react-bootstrap";
import "bootstrap/dist/css/bootstrap.min.css";

const API_URL = "http://localhost:8000/api/auth/register/";

export default function App() {
  const [formData, setFormData] = useState({ email: "", password: "" });
  const [isSuccess, setIsSuccess] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (response.ok) {
        setIsSuccess(true);
      } else {
        if (data.detail) {
          setError(data.detail);
        } else if (typeof data === "object") {
          const messages = Object.entries(data)
            .map(([field, errors]) => {
              const fieldName = field.charAt(0).toUpperCase() + field.slice(1);
              const errText = Array.isArray(errors) ? errors.join(" ") : errors;
              return `${fieldName}: ${errText}`;
            })
            .join(" | ");
          setError(messages || "Please check the entered data.");
        } else {
          setError("Error during registration. Please check your data.");
        }
      }
    } catch (err) {
      setError(
        "Failed to connect to the server. Please ensure Django is running.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container className="d-flex justify-content-center align-items-center min-vh-100">
      <Card
        style={{ width: "100%", maxWidth: "400px" }}
        className="shadow-sm p-3"
      >
        <Card.Body>
          {isSuccess ? (
            <div className="text-center my-3">
              <h3 className="text-success mb-3">🎉 Welcome!</h3>
              <p className="text-muted mb-4">
                Your account has been created successfully.
              </p>
              <Button
                variant="outline-primary"
                onClick={() => {
                  setIsSuccess(false);
                  setFormData({ email: "", password: "" });
                }}
              >
                Register another account
              </Button>
            </div>
          ) : (
            <>
              <Card.Title className="text-center mb-4 fs-3 fw-bold">
                Create account
              </Card.Title>

              {error && <Alert variant="danger">{error}</Alert>}

              <Form onSubmit={handleSubmit}>
                <Form.Group className="mb-3" controlId="formEmail">
                  <Form.Label>Email</Form.Label>
                  <Form.Control
                    type="email"
                    placeholder="name@example.com"
                    required
                    value={formData.email}
                    onChange={(e) =>
                      setFormData({ ...formData, email: e.target.value })
                    }
                  />
                </Form.Group>

                <Form.Group className="mb-4" controlId="formPassword">
                  <Form.Label>Password</Form.Label>
                  <Form.Control
                    type="password"
                    placeholder="••••••••"
                    required
                    value={formData.password}
                    onChange={(e) =>
                      setFormData({ ...formData, password: e.target.value })
                    }
                  />
                </Form.Group>

                <Button
                  variant="primary"
                  type="submit"
                  className="w-100 d-flex justify-content-center align-items-center gap-2"
                  disabled={loading}
                >
                  {loading && <Spinner animation="border" size="sm" />}
                  {loading ? "Loading..." : "Register"}
                </Button>
              </Form>
            </>
          )}
        </Card.Body>
      </Card>
    </Container>
  );
}
