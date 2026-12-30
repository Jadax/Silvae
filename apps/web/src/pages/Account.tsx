import { useState } from "react";
import { UnsyncedChangesError, useAuth } from "../lib/auth";
import SettingsPanel from "../components/SettingsPanel";

export default function Account() {
  const { status, user, signOutUser, deleteAccount, leaveGuest } = useAuth();
  const guest = status === "guest";
  const localOnly = status === "local" || guest;
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function signOutSafely() {
    setBusy(true);
    setMessage(null);
    try {
      await signOutUser();
    } catch (err) {
      if (
        err instanceof UnsyncedChangesError &&
        window.confirm(
          `${err.message} (you may be offline). Signing out now removes them from this device. Sign out anyway?`,
        )
      ) {
        await signOutUser({ force: true });
      } else if (!(err instanceof UnsyncedChangesError)) {
        setMessage("Couldn't sign out. Please try again.");
      }
    } finally {
      setBusy(false);
    }
  }

  async function deleteEverything() {
    const ok = window.confirm(
      "Delete your account and everything in it? Your plants, care history, journal photos and preferences are removed from every device. This can't be undone.",
    );
    if (!ok) return;
    setBusy(true);
    setMessage(null);
    try {
      await deleteAccount();
    } catch (err) {
      setMessage(
        err instanceof Error && err.message === "requires-recent-login"
          ? "Your plant data is deleted. For your security, sign out, sign back in, then tap Delete account again to remove the account itself."
          : "Couldn't delete everything. Check your connection and try again.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <h1>Account</h1>
      <div className="card" style={{ maxWidth: 440 }}>
        <p>
          <strong>{localOnly ? (guest ? "Guest" : "This device") : user?.displayName ?? user?.email}</strong>
        </p>
        <p className="muted">
          {guest
            ? "You're trying Silvae without an account. Your plants, care history and preferences stay on this device. Sign in to sync them across your phones and the web."
            : localOnly
              ? "Silvae is running offline in this browser. Your plants, care history and preferences stay on this device."
              : "Your plants, care history, journal photos and preferences sync to every device you sign in on. Your location stays on this device."}
        </p>
        {guest && (
          <button className="btn secondary" onClick={leaveGuest}>
            Sign in to sync
          </button>
        )}
        {!localOnly && (
          <button className="btn secondary" disabled={busy} onClick={() => void signOutSafely()}>
            {busy ? "Working..." : "Sign out"}
          </button>
        )}
        {message && <p className="form-error" role="alert">{message}</p>}
      </div>
      <div className="card" style={{ maxWidth: 440 }}>
        <h2>Silvae Plus</h2>
        <p className="muted">
          Unlimited plant photo IDs and health checks. The free plan includes 5 photo IDs a month. Subscribe in the
          Android app on Google Play, then sign in here with the same account to unlock it on the web too. No ads and
          no data selling, ever.
        </p>
        <a
          className="btn secondary"
          href="https://play.google.com/store/apps/details?id=org.silvae"
          target="_blank"
          rel="noreferrer"
        >
          Get Silvae Plus on Google Play
        </a>
      </div>
      <div className="card" style={{ maxWidth: 440 }}>
        <h2>Something not right?</h2>
        <p className="muted">
          Tell me what happened and I'll look into it. Opens your email app with a few prompts.
        </p>
        <a
          className="btn secondary"
          href="mailto:astraiva.apps@gmail.com?subject=Silvae%20feedback&body=What%20happened%3A%0A%0A%0AWhat%20I%20expected%3A%0A%0A%0A"
        >
          Send feedback
        </a>
      </div>
      <SettingsPanel />
      {!localOnly && (
        <div className="card" style={{ maxWidth: 440 }}>
          <h2>Delete account and data</h2>
          <p className="muted">Removes your account and everything you've added, on every device.</p>
          <button className="delete-link" disabled={busy} onClick={() => void deleteEverything()}>
            Delete my account
          </button>
        </div>
      )}
    </>
  );
}
