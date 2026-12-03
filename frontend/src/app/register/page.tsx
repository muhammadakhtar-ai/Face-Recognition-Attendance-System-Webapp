"use client";
import { useEffect, useRef, useState } from "react";
import { apiFetch } from "@/lib/api";
import { useToast } from "@/components/ToastProvider";
import { UserPlus, Camera, RefreshCw, CheckCircle2, XCircle, Upload } from "lucide-react";

interface Student { id: string; roll_number: string; name: string; email: string; department: string; father_name?: string; gender?: string; education_level?: string; class_name?: string; section?: string; semester?: number | null; photo_count: number; }

const LEVELS = ["Under Intermediate", "Intermediate", "BS"];
const inputCls = "mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500";

export default function RegisterPage() {
  const { toast } = useToast();
  const [form, setForm] = useState({ roll_number: "", name: "", email: "", department: "", father_name: "", gender: "", education_level: "", class_name: "", section: "", semester: "" });
  const [student, setStudent] = useState<Student | null>(null);
  const [photos, setPhotos] = useState(0);
  const [cameraOn, setCameraOn] = useState(false);
  const [capturing, setCapturing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const set = (k: string, v: string) => setForm((f) => ({ ...f, [k]: v }));

  const stopCamera = () => {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    setCameraOn(false);
  };

  useEffect(() => () => stopCamera(), []);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 640 }, height: { ideal: 480 } } });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }
      setCameraOn(true);
    } catch {
      setError("Camera access denied or unavailable. Allow camera permission and retry.");
    }
  };

  const createStudent = async () => {
    setBusy(true); setError("");
    try {
      const payload: any = {
        ...form,
        semester: form.education_level === "BS" && form.semester ? Number(form.semester) : null,
      };
      if (form.education_level === "BS") { payload.class_name = ""; payload.section = ""; }
      const data = await apiFetch("/students", { method: "POST", body: JSON.stringify(payload) });
      setStudent(data);
      setPhotos(0);
      toast("Student registered — now capture face photos");
    } catch (e: any) { setError(e.message); }
    finally { setBusy(false); }
  };

  const captureFrame = async () => {
    if (!student || !videoRef.current || capturing) return;
    setCapturing(true);
    try {
      const canvas = document.createElement("canvas");
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;
      canvas.getContext("2d")!.drawImage(videoRef.current, 0, 0);
      const image = canvas.toDataURL("image/jpeg", 0.85);
      const res = await apiFetch("/dataset/capture", { method: "POST", body: JSON.stringify({ student_id: student.id, image, save: true }) });
      setPhotos(res.photo_count ?? photos + 1);
      if (res.photo_count >= 15) toast("15 photos captured — ready to train");
    } catch (e: any) { setError(e.message); }
    finally { setCapturing(false); }
  };

  const fileToDataUrl = (file: File): Promise<string> =>
    new Promise((resolve, reject) => {
      const url = URL.createObjectURL(file);
      const img = new Image();
      img.onload = () => {
        const maxDim = 640;
        const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(img.width * scale);
        canvas.height = Math.round(img.height * scale);
        canvas.getContext("2d")!.drawImage(img, 0, 0, canvas.width, canvas.height);
        URL.revokeObjectURL(url);
        resolve(canvas.toDataURL("image/jpeg", 0.85));
      };
      img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("Could not read image")); };
      img.src = url;
    });

  const uploadPhotos = async (files: FileList | null) => {
    if (!student || !files || files.length === 0 || uploading) return;
    setUploading(true); setError("");
    let accepted = 0;
    let lastCount = photos;
    let lastError = "";
    for (const file of Array.from(files)) {
      try {
        const image = await fileToDataUrl(file);
        const res = await apiFetch("/dataset/capture", { method: "POST", body: JSON.stringify({ student_id: student.id, image, save: true }) });
        accepted += 1;
        lastCount = res.photo_count ?? lastCount + 1;
        setPhotos(lastCount);
      } catch (e: any) {
        lastError = e.message || "rejected";
      }
    }
    if (accepted > 0) toast(`${accepted} photo${accepted > 1 ? "s" : ""} uploaded`);
    if (accepted < files.length) setError(`${files.length - accepted} photo(s) not accepted${lastError ? ` — ${lastError}` : ""}. Use clear photos with one visible face.`);
    if (lastCount >= 15) toast("15 photos ready — ready to train");
    setUploading(false);
    if (fileRef.current) fileRef.current.value = "";
  };

  const reset = () => {
    stopCamera();
    setStudent(null); setPhotos(0);
    setForm({ roll_number: "", name: "", email: "", department: "", father_name: "", gender: "", education_level: "", class_name: "", section: "", semester: "" });
  };

  const isBS = form.education_level === "BS";
  const formInvalid = busy || !form.roll_number || !form.name || !form.email || !form.department || !form.education_level || (isBS && !form.semester);

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Register Student</h1>
        <p className="text-sm text-slate-500">Create the student record, then capture at least 15 face photos.</p>
      </div>

      {error && <div className="flex items-start gap-2 bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-xl px-4 py-3"><XCircle className="w-4 h-4 mt-0.5 shrink-0" />{error}</div>}

      {!student ? (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6">
          <div className="grid sm:grid-cols-2 gap-4">
            <label className="text-sm font-medium text-slate-700">Roll Number
              <input value={form.roll_number} onChange={(e) => set("roll_number", e.target.value)} className={inputCls} placeholder="e.g. CS-2024-001" />
            </label>
            <label className="text-sm font-medium text-slate-700">Full Name
              <input value={form.name} onChange={(e) => set("name", e.target.value)} className={inputCls} placeholder="e.g. Ayesha Khan" />
            </label>
            <label className="text-sm font-medium text-slate-700">Father Name
              <input value={form.father_name} onChange={(e) => set("father_name", e.target.value)} className={inputCls} placeholder="e.g. Muhammad Khan" />
            </label>
            <label className="text-sm font-medium text-slate-700">Gender
              <select value={form.gender} onChange={(e) => set("gender", e.target.value)} className={inputCls}>
                <option value="">Select gender</option>
                <option value="Male">Male</option>
                <option value="Female">Female</option>
              </select>
            </label>
            <label className="text-sm font-medium text-slate-700">Email
              <input type="email" value={form.email} onChange={(e) => set("email", e.target.value)} className={inputCls} placeholder="student@example.com" />
            </label>
            <label className="text-sm font-medium text-slate-700">Department
              <input value={form.department} onChange={(e) => set("department", e.target.value)} className={inputCls} placeholder="e.g. Computer Science" />
            </label>
            <label className="text-sm font-medium text-slate-700">Education Level
              <select value={form.education_level} onChange={(e) => set("education_level", e.target.value)} className={inputCls}>
                <option value="">Select level</option>
                {LEVELS.map((l) => <option key={l} value={l}>{l}</option>)}
              </select>
            </label>
            {isBS ? (
              <label className="text-sm font-medium text-slate-700">Semester
                <select value={form.semester} onChange={(e) => set("semester", e.target.value)} className={inputCls}>
                  <option value="">Select semester</option>
                  {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
              </label>
            ) : form.education_level ? (
              <>
                <label className="text-sm font-medium text-slate-700">Class
                  <input value={form.class_name} onChange={(e) => set("class_name", e.target.value)} className={inputCls} placeholder="e.g. 9th, 1st Year" />
                </label>
                <label className="text-sm font-medium text-slate-700">Section
                  <input value={form.section} onChange={(e) => set("section", e.target.value)} className={inputCls} placeholder="e.g. A" />
                </label>
              </>
            ) : null}
          </div>
          <button onClick={createStudent} disabled={formInvalid} className="mt-6 inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold px-5 py-2.5 rounded-lg">
            <UserPlus className="w-4 h-4" /> {busy ? "Creating…" : "Create Student"}
          </button>
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-semibold text-slate-900">{student.name} <span className="text-slate-400 font-normal">({student.roll_number})</span></p>
              <p className="text-sm text-slate-500">{student.email} · {student.department}{student.education_level ? ` · ${student.education_level}` : ""}{student.education_level === "BS" && student.semester ? ` · Semester ${student.semester}` : ""}{student.education_level && student.education_level !== "BS" && student.class_name ? ` · Class ${student.class_name}${student.section ? ` (${student.section})` : ""}` : ""}</p>
            </div>
            <button onClick={reset} className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800"><RefreshCw className="w-4 h-4" /> New student</button>
          </div>

          <div className="rounded-xl overflow-hidden bg-slate-900 aspect-video flex items-center justify-center">
            {cameraOn ? (
              <video ref={videoRef} className="w-full h-full object-cover" autoPlay playsInline muted />
            ) : (
              <div className="text-center text-slate-400 text-sm">
                <Camera className="w-8 h-8 mx-auto mb-2" />
                Camera is off
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {!cameraOn ? (
              <button onClick={startCamera} className="inline-flex items-center gap-2 bg-slate-900 text-white text-sm font-semibold px-4 py-2 rounded-lg"><Camera className="w-4 h-4" /> Start Camera</button>
            ) : (
              <>
                <button onClick={captureFrame} disabled={capturing} className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold px-4 py-2 rounded-lg">
                  <Camera className="w-4 h-4" /> {capturing ? "Capturing…" : "Capture Photo"}
                </button>
                <button onClick={stopCamera} className="text-sm text-slate-500 hover:text-slate-800">Stop camera</button>
              </>
            )}
            <input ref={fileRef} type="file" accept="image/*" multiple className="hidden" onChange={(e) => uploadPhotos(e.target.files)} />
            <button onClick={() => fileRef.current?.click()} disabled={uploading} className="inline-flex items-center gap-2 bg-white border border-slate-300 hover:bg-slate-50 disabled:opacity-50 text-slate-700 text-sm font-semibold px-4 py-2 rounded-lg">
              <Upload className="w-4 h-4" /> {uploading ? "Uploading…" : "Upload Photos"}
            </button>
            <span className="ml-auto text-sm font-semibold text-slate-700 flex items-center gap-1.5">
              {photos >= 15 ? <CheckCircle2 className="w-4 h-4 text-emerald-600" /> : null}
              {photos} / 15 photos
            </span>
          </div>
          <p className="text-xs text-slate-400">Tip: capture from slightly different angles and expressions for better recognition. Uploaded photos go through the same face check — use clear photos with one visible face.</p>
        </div>
      )}
    </div>
  );
}
