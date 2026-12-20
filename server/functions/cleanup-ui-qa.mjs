import fs from "node:fs";
import { initializeApp, cert } from "firebase-admin/app";
import { getFirestore } from "firebase-admin/firestore";
import { getAuth } from "firebase-admin/auth";
const sa = JSON.parse(fs.readFileSync("C:/Dev/Silvae/firebase-service-account.json", "utf8"));
const app = initializeApp({ credential: cert(sa) });
const db = getFirestore(app), auth = getAuth(app);
const u = await auth.getUserByEmail("qa.plus.ui.20261220@example.com").catch(() => null);
if (u) {
  await db.collection("users").doc(u.uid).delete().catch(()=>{});
  await db.collection("usage").doc(u.uid).delete().catch(()=>{});
  await db.collection("entitlements").doc(u.uid).delete().catch(()=>{});
  await auth.deleteUser(u.uid);
  console.log("deleted QA user", u.uid);
} else console.log("no QA user found");
