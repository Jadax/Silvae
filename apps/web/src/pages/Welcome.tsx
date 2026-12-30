import { useEffect, useState } from "react";
import { useAuth } from "../lib/auth";

function friendlyAuthError(err: unknown): string {
  const code = err instanceof Error && "code" in err ? String((err as { code: unknown }).code) : "";
  if (code === "auth/email-already-in-use") return "That email already has an account - try signing in instead.";
  if (code === "auth/invalid-credential" || code === "auth/wrong-password") return "That email and password don't match.";
  if (code === "auth/user-not-found") return "No account found for that email.";
  if (code === "auth/weak-password") return "Choose a password with at least 6 characters.";
  if (code === "auth/invalid-email") return "That doesn't look like a valid email address.";
  if (code === "auth/popup-blocked") return "The sign-in popup was blocked. Please allow popups for this site.";
  if (code === "auth/cancelled-popup-request") return "Sign-in was cancelled.";
  return err instanceof Error ? err.message : "Something went wrong. Please try again.";
}

/**
 * The mandatory registration/sign-in gate. Rendered full-screen, with no nav
 * chrome, whenever there's no signed-in account.
 */
export default function Welcome() {
  const { signUp, signIn, signInGoogle, continueAsGuest, notice, dismissNotice } = useAuth();
  const [mode, setMode] = useState<"signup" | "signin">("signup");

  // Coming back from Google with an existing password account: point them at sign-in.
  useEffect(() => {
    if (notice) setMode("signin");
  }, [notice]);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [googleBusy, setGoogleBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "signup") await signUp(email, password, name);
      else await signIn(email, password);
    } catch (err) {
      setError(friendlyAuthError(err));
    } finally {
      setBusy(false);
    }
  }

  async function withGoogle() {
    setError(null);
    setGoogleBusy(true);
    try {
      await signInGoogle();
    } catch (err) {
      setError(friendlyAuthError(err));
    } finally {
      setGoogleBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-brand">
        <span className="brand-mark" aria-hidden>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
            <path d="M20 4.5C12.5 4.5 6 8.3 6 14c0 2.9 2.2 5 5.2 5C17 19 20 12.5 20 4.5Z" />
            <path d="M4 20c2.5-4.8 6.2-7.9 11-10" />
          </svg>
        </span>
        <strong>Silvae</strong>
        <small>Grow happy</small>
      </div>

      <section className="card auth-card">
        <span className="eyebrow">{mode === "signup" ? "Create your account" : "Welcome back"}</span>
        <h1>{mode === "signup" ? "Let's grow something" : "Good to see you"}</h1>
        <p className="muted">
          {mode === "signup"
            ? "Your plants, photos, and care history stay safe and synced across all your devices."
            : "Sign in to pick up where you left off."}
        </p>

        {notice && (
          <p className="form-error" role="alert">
            {notice}{" "}
            <button type="button" className="text-link" onClick={dismissNotice}>
              Dismiss
            </button>
          </p>
        )}

        <form onSubmit={(e) => void submit(e)}>
          {mode === "signup" && (
            <label>
              Name
              <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Your name" autoComplete="name" required />
            </label>
          )}
          <label>
            Email
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" required />
          </label>
          <label>
            Password
            <div className="password-field">
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                minLength={6}
                autoComplete={mode === "signup" ? "new-password" : "current-password"}
                required
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword((v) => !v)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                tabIndex={-1}
              >
                {showPassword ? "Hide" : "Show"}
              </button>
            </div>
          </label>
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="btn sun" disabled={busy} type="submit">
            {busy ? "Please wait..." : mode === "signup" ? "Create account" : "Sign in"}
          </button>
        </form>

        <div className="auth-divider"><span>or</span></div>

        <button className="btn secondary" onClick={() => void withGoogle()} disabled={googleBusy}>
          {googleBusy ? "Please wait..." : "Continue with Google"}
        </button>

        <div className="auth-divider"><span>or</span></div>

        <button className="btn secondary" type="button" onClick={continueAsGuest}>
          Try it without an account
        </button>
        <p className="muted auth-guest-note">
          Start with your first plant. Your garden stays on this device until you sign in.
        </p>

        <p className="muted auth-switch">
          {mode === "signup" ? "Already have an account?" : "New here?"}{" "}
          <button type="button" className="text-link" onClick={() => { setMode(mode === "signup" ? "signin" : "signup"); setError(null); }}>
            {mode === "signup" ? "Sign in" : "Create an account"}
          </button>
        </p>
      </section>
    </div>
  );
}
