"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  Users,
  UserCheck,
  UserX,
  Clock,
  BrainCircuit,
  TrendingUp,
  Camera,
  GraduationCap,
  Search,
  FileText,
  AlertCircle,
  Database,
  Activity,
  UserPlus,
  Calendar,
  ScanFace,
  Sparkles,
} from "lucide-react";
import { apiFetch } from "@/lib/api";

export default function Dashboard() {
  const [students, setStudents] = useState<any[]>([]);
  const [report, setReport] = useState<any | null>(null);
  const [model, setModel] = useState<any | null>(null);
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError(null);
      try {
        const [reportData, modelData, logsData, studentsData] = await Promise.all([
          apiFetch("/attendance/daily-report"),
          apiFetch("/model/status").catch(() => null),
          apiFetch("/system/logs").catch(() => []),
          apiFetch("/students?include_inactive=true").catch(() => []),
        ]);
        setReport(reportData);
        setModel(modelData);
        setLogs(Array.isArray(logsData) ? logsData : []);
        setStudents(Array.isArray(studentsData) ? studentsData : []);
      } catch {
        setError("The dashboard could not load the latest attendance data. Please confirm the backend service is running, then refresh this page.");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const studentByRoll = useMemo(
    () => Object.fromEntries(students.map((s) => [s.roll_number, s])),
    [students]
  );

  const activeModel = model?.active_model ?? null;
  const modelVersion = activeModel?.version_tag ?? activeModel?.version ?? null;
  const modelAccuracy = activeModel?.validation_accuracy ?? activeModel?.accuracy ?? null;
  const modelStudents = activeModel?.total_students ?? activeModel?.students_trained ?? null;
  const lastTrained = activeModel?.trained_at
    ? new Date(activeModel.trained_at).toLocaleString()
    : "Not trained yet";

  const roster: any[] = report?.roster ?? [];
  const filteredRoster = roster.filter(
    (r) =>
      (r.student_name || "").toLowerCase().includes(search.toLowerCase()) ||
      (r.roll_number || "").toLowerCase().includes(search.toLowerCase())
  );

  const weeklyTrend: any[] = report?.weekly_trend ?? [];
  const maxPresent = Math.max(...weeklyTrend.map((d) => d.present ?? 0), 1);
  const rate = report?.attendance_percentage ?? 0;

  const todayLabel = report?.date
    ? new Date(report.date + "T00:00:00").toLocaleDateString("en-US", {
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric",
      })
    : new Date().toLocaleDateString("en-US", {
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric",
      });

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[70vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-14 w-14 border-b-2 border-indigo-600 mx-auto" />
          <p className="mt-4 text-slate-500 font-medium">Synchronizing institutional attendance metrics…</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* ── Institutional hero band ─────────────────────────────── */}
      <section className="relative overflow-hidden rounded-[2rem] text-white shadow-xl ring-1 ring-white/10">
        {/* layered backdrop: deep gradient + glow fields */}
        <div
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(60rem 30rem at 88% -10%, rgba(56,189,248,0.28), transparent 60%), radial-gradient(50rem 26rem at -12% 112%, rgba(99,102,241,0.32), transparent 60%), radial-gradient(30rem 16rem at 55% 120%, rgba(245,197,66,0.10), transparent 60%), linear-gradient(115deg, #050A18 0%, #0B1B3A 48%, #1B1446 100%)",
          }}
        />
        {/* fine grid pattern, fading toward the edges */}
        <div
          className="absolute inset-0"
          style={{
            backgroundImage:
              "linear-gradient(rgba(148,197,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(148,197,255,0.07) 1px, transparent 1px)",
            backgroundSize: "44px 44px",
            WebkitMaskImage:
              "radial-gradient(ellipse 90% 90% at 30% 15%, black 25%, transparent 78%)",
            maskImage:
              "radial-gradient(ellipse 90% 90% at 30% 15%, black 25%, transparent 78%)",
          }}
        />
        {/* face-scan rings motif */}
        <div className="absolute -right-24 top-1/2 -translate-y-1/2 hidden lg:flex items-center justify-center pointer-events-none">
          <div className="w-[430px] h-[430px] rounded-full border border-cyan-300/10 flex items-center justify-center">
            <div className="w-[310px] h-[310px] rounded-full border border-cyan-300/15 flex items-center justify-center">
              <div className="w-[195px] h-[195px] rounded-full border border-sky-300/20 bg-white/[0.03] backdrop-blur-[2px] flex items-center justify-center">
                <ScanFace className="w-16 h-16 text-cyan-200/50" strokeWidth={1.25} />
              </div>
            </div>
          </div>
        </div>
        {/* top accent line */}
        <div className="absolute top-0 inset-x-0 h-1 bg-gradient-to-r from-cyan-400 via-indigo-400 to-amber-300" />

        <div className="relative p-7 sm:p-10">
          <span className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/15 px-3.5 py-1.5 backdrop-blur text-[11px] font-bold tracking-[0.22em] text-sky-200 uppercase">
            <Sparkles className="w-3.5 h-3.5 text-amber-300" />
            Visora • Biometric Attendance Suite
          </span>
          <div className="mt-5 flex flex-wrap items-start justify-between gap-6">
            <div className="max-w-2xl">
              <h1 className="text-4xl sm:text-5xl font-extrabold leading-[1.08] tracking-tight">
                Institutional
                <span className="block bg-gradient-to-r from-cyan-300 via-sky-400 to-indigo-300 bg-clip-text text-transparent">
                  Attendance Overview
                </span>
              </h1>
              <p className="mt-3 text-sm sm:text-base text-sky-200 font-medium flex items-center gap-2">
                <span className="relative flex h-2.5 w-2.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-60" />
                  <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-400" />
                </span>
                Live biometric metrics synchronized with MongoDB database
              </p>
              <p className="mt-3 text-sm leading-relaxed text-slate-300/90">
                Every check-in across the institution is verified against the enrolled face
                registry and recorded the moment it happens. This overview brings together
                today&apos;s presence, approved leave, recognition-model health and the
                seven-day attendance trend — one authoritative view for administrators,
                coordinators and academic leadership.
              </p>
            </div>
            <div className="flex flex-col items-stretch gap-3 min-w-[230px]">
              <div className="rounded-2xl bg-white/10 border border-white/15 px-4 py-3.5 backdrop-blur shadow-inner">
                <p className="text-[11px] uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                  <Calendar className="w-3.5 h-3.5 text-cyan-300" /> Reporting day
                </p>
                <p className="font-semibold mt-1 text-[15px]">{todayLabel}</p>
              </div>
              <Link
                href="/recognition"
                className="flex items-center justify-center gap-2 bg-gradient-to-r from-cyan-500 to-indigo-500 hover:brightness-110 active:scale-[0.99] text-white px-5 py-3 rounded-2xl font-semibold transition shadow-lg shadow-indigo-600/40"
              >
                <Camera className="w-5 h-5" /> Start Live Recognition
              </Link>
            </div>
          </div>
          <div className="mt-7 pt-5 border-t border-white/10 flex flex-wrap gap-2.5 text-xs font-medium">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 hover:bg-white/15 transition border border-white/15 px-3 py-1.5 backdrop-blur">
              <Database className="w-3.5 h-3.5 text-sky-300" /> Database — MongoDB Atlas connected
            </span>
            {activeModel && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 hover:bg-white/15 transition border border-white/15 px-3 py-1.5 backdrop-blur">
                <BrainCircuit className="w-3.5 h-3.5 text-violet-300" />
                Recognition model — Active{modelVersion ? ` · ${modelVersion}` : ""}
              </span>
            )}
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 hover:bg-white/15 transition border border-white/15 px-3 py-1.5 backdrop-blur">
              <Activity className="w-3.5 h-3.5 text-emerald-300" /> Register — {students.length} student records on file
            </span>
          </div>
        </div>
      </section>

      {error && (
        <div className="bg-rose-50 border border-rose-200 text-rose-700 px-4 py-3 rounded-2xl flex items-center gap-2 text-sm">
          <AlertCircle className="w-5 h-5 shrink-0" /> {error}
        </div>
      )}

      {/* ── Key performance indicators ──────────────────────────── */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <StatCard
          icon={<Users className="w-6 h-6 text-indigo-600" />}
          bg="bg-indigo-50"
          label="Enrolled Students"
          value={report?.total_students ?? 0}
          description="Active learners registered in the institutional biometric registry."
        />
        <StatCard
          icon={<UserCheck className="w-6 h-6 text-emerald-600" />}
          bg="bg-emerald-50"
          label="Present Today"
          value={report?.present_count ?? 0}
          description="Identities confirmed through live face recognition during today's sessions."
        />
        <StatCard
          icon={<UserX className="w-6 h-6 text-rose-600" />}
          bg="bg-rose-50"
          label="Absent Today"
          value={report?.absent_count ?? 0}
          description="Enrolled students with no verified check-in recorded so far today."
        />
        <StatCard
          icon={<Clock className="w-6 h-6 text-amber-600" />}
          bg="bg-amber-50"
          label="On Approved Leave"
          value={report?.leave_count ?? 0}
          description="Students excused for today through an approved leave entry in the register."
        />
      </section>

      {/* ── Attendance rate band ────────────────────────────────── */}
      <section className="bg-white rounded-3xl border border-slate-200 shadow-sm p-6 sm:p-7">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="max-w-xl">
            <h2 className="text-lg font-bold text-slate-900">Today&apos;s Institutional Attendance Rate</h2>
            <p className="text-sm text-slate-500 mt-1 leading-relaxed">
              The proportion of the active student body whose presence has been biometrically
              verified today. The rate updates automatically as recognition stations record
              new check-ins throughout the day.
            </p>
          </div>
          <div className="text-right">
            <p className="text-4xl font-extrabold text-slate-900">{rate}%</p>
            <p className="text-xs text-slate-400 font-medium mt-1">
              {report?.present_count ?? 0} of {report?.total_students ?? 0} students verified present
            </p>
          </div>
        </div>
        <div className="mt-5 w-full bg-slate-100 rounded-full h-3 overflow-hidden">
          <div
            className="h-3 rounded-full bg-gradient-to-r from-indigo-600 via-sky-500 to-emerald-500 transition-all duration-700"
            style={{ width: `${Math.min(100, Math.max(0, rate))}%` }}
          />
        </div>
      </section>

      {/* ── Trend + model health ────────────────────────────────── */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className={`${activeModel ? "lg:col-span-2" : "lg:col-span-3"} bg-white rounded-3xl border border-slate-200 shadow-sm p-6 sm:p-7`}>
          <div className="flex flex-wrap items-start justify-between gap-2 mb-2">
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-indigo-600" /> Seven-Day Attendance Trend
              </h2>
              <p className="text-sm text-slate-500 mt-1">
                Verified daily presence across the institution for the last seven days,
                with the attendance rate achieved on each day.
              </p>
            </div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Last 7 days</span>
          </div>
          {weeklyTrend.length === 0 ? (
            <p className="text-sm text-slate-400 text-center py-14">
              No attendance history is available yet. The trend will appear here as soon as
              the first recognition sessions are recorded.
            </p>
          ) : (
            <div className="flex items-end justify-between gap-3 h-48 mt-6">
              {weeklyTrend.map((d) => (
                <div key={d.date} className="flex-1 flex flex-col items-center gap-2">
                  <span className="text-sm font-bold text-slate-800">{d.present}</span>
                  <div
                    className="w-full max-w-[52px] rounded-t-xl bg-gradient-to-t from-indigo-700 to-sky-400 transition-all"
                    style={{ height: `${Math.max(4, ((d.present ?? 0) / maxPresent) * 130)}px` }}
                    title={`${d.present} present • ${d.absent} absent • ${d.rate}% attendance`}
                  />
                  <span className="text-xs text-slate-500 font-medium">{d.date}</span>
                  <span className="text-[11px] text-slate-400">{d.rate}%</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {activeModel && (
        <div className="bg-white rounded-3xl border border-slate-200 shadow-sm p-6 sm:p-7">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <BrainCircuit className="w-5 h-5 text-violet-600" /> Recognition Model Health
          </h2>
          <p className="text-sm text-slate-500 mt-1 leading-relaxed">
            The active face-recognition model that verifies every check-in, with its most
            recent training summary.
          </p>
            <div className="space-y-4 mt-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500">Active version</span>
                <span className="font-mono text-sm font-semibold bg-violet-50 text-violet-700 px-2.5 py-1 rounded-lg">
                  {modelVersion ?? "—"}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500">Validation accuracy</span>
                <span className="text-lg font-bold text-slate-900">
                  {modelAccuracy !== null && modelAccuracy !== undefined ? `${modelAccuracy}%` : "—"}
                </span>
              </div>
              {typeof modelAccuracy === "number" && (
                <div className="w-full bg-slate-100 rounded-full h-2.5 overflow-hidden">
                  <div className="bg-violet-500 h-2.5 rounded-full" style={{ width: `${Math.min(100, modelAccuracy)}%` }} />
                </div>
              )}
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-500">Students encoded</span>
                <span className="font-semibold">{modelStudents ?? "—"}</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-500">Last trained</span>
                <span className="font-medium text-right">{lastTrained}</span>
              </div>
              <Link
                href="/model"
                className="block text-center bg-violet-600 hover:bg-violet-700 text-white py-2.5 rounded-xl font-semibold transition"
              >
                Manage Recognition Model
              </Link>
            </div>
        </div>
        )}
      </section>

      {/* ── Today's roster ──────────────────────────────────────── */}
      <section className="bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-6 sm:p-7 pb-4 flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <GraduationCap className="w-5 h-5 text-indigo-600" /> Today&apos;s Attendance Roster
            </h2>
            <p className="text-sm text-slate-500 mt-1">
              The complete register for today — each student&apos;s verification status,
              check-in time and face-match distance, straight from the live database.
            </p>
          </div>
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search name or roll number…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9 pr-4 py-2 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 w-64 max-w-full"
            />
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[980px] text-sm text-left">
            <thead>
              <tr className="text-left text-slate-500 border-y border-slate-100 bg-slate-50/60 text-xs uppercase">
                <th className="px-6 py-3 font-semibold">Roll No</th>
                <th className="px-6 py-3 font-semibold">Student</th>
                <th className="px-6 py-3 font-semibold">Father Name</th>
                <th className="px-6 py-3 font-semibold">Gender</th>
                <th className="px-6 py-3 font-semibold">Department</th>
                <th className="px-6 py-3 font-semibold">Status</th>
                <th className="px-6 py-3 font-semibold">Check-In</th>
                <th className="px-6 py-3 font-semibold">Face Distance</th>
              </tr>
            </thead>
            <tbody>
              {filteredRoster.map((r) => (
                <tr key={r.roll_number} className="border-b border-slate-50 hover:bg-slate-50/60">
                  <td className="px-6 py-3 font-mono font-medium">{r.roll_number}</td>
                  <td className="px-6 py-3 font-semibold text-slate-900">{r.student_name}</td>
                  <td className="px-6 py-3 text-slate-600">{studentByRoll[r.roll_number]?.father_name || "—"}</td>
                  <td className="px-6 py-3 text-slate-600">{studentByRoll[r.roll_number]?.gender || "—"}</td>
                  <td className="px-6 py-3 text-slate-600">{r.department}</td>
                  <td className="px-6 py-3">
                    <span
                      className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                        r.status === "Present"
                          ? "bg-emerald-100 text-emerald-700"
                          : r.status === "Leave"
                            ? "bg-amber-100 text-amber-700"
                            : "bg-rose-100 text-rose-700"
                      }`}
                    >
                      {r.status}
                    </span>
                  </td>
                  <td className="px-6 py-3 font-mono text-slate-600">{r.check_in_time}</td>
                  <td className="px-6 py-3 font-mono text-slate-600">{r.face_distance}</td>
                </tr>
              ))}
              {filteredRoster.length === 0 && (
                <tr>
                  <td colSpan={8} className="px-6 py-10 text-center text-slate-400">
                    {roster.length === 0
                      ? "No students are on today's roster yet. Register the first student to begin building the institutional register."
                      : "No students match your search. Try a different name or roll number."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* ── Actions + activity ──────────────────────────────────── */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-white rounded-3xl border border-slate-200 shadow-sm p-6 sm:p-7">
          <h2 className="text-lg font-bold text-slate-900">Administrative Quick Actions</h2>
          <p className="text-sm text-slate-500 mt-1 mb-5">
            The everyday operations of the attendance office, one tap away.
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <Link href="/register" className="flex items-start gap-3 p-4 rounded-2xl bg-indigo-50 hover:bg-indigo-100 transition">
              <UserPlus className="w-5 h-5 text-indigo-600 mt-0.5 shrink-0" />
              <div>
                <p className="font-semibold text-sm text-slate-900">Register a Student</p>
                <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">Enrol a new student and capture the face dataset used for recognition.</p>
              </div>
            </Link>
            <Link href="/recognition" className="flex items-start gap-3 p-4 rounded-2xl bg-emerald-50 hover:bg-emerald-100 transition">
              <Camera className="w-5 h-5 text-emerald-600 mt-0.5 shrink-0" />
              <div>
                <p className="font-semibold text-sm text-slate-900">Live Recognition</p>
                <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">Open the camera station and mark attendance by face verification.</p>
              </div>
            </Link>
            <Link href="/attendance" className="flex items-start gap-3 p-4 rounded-2xl bg-amber-50 hover:bg-amber-100 transition">
              <Calendar className="w-5 h-5 text-amber-600 mt-0.5 shrink-0" />
              <div>
                <p className="font-semibold text-sm text-slate-900">Attendance Records</p>
                <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">Review history, manage leave and download daily and monthly registers.</p>
              </div>
            </Link>
            <Link href="/students" className="flex items-start gap-3 p-4 rounded-2xl bg-sky-50 hover:bg-sky-100 transition">
              <Users className="w-5 h-5 text-sky-600 mt-0.5 shrink-0" />
              <div>
                <p className="font-semibold text-sm text-slate-900">Student Directory</p>
                <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">Browse the full register with class, section and semester details.</p>
              </div>
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-3xl border border-slate-200 shadow-sm p-6 sm:p-7">
          <div className="flex items-start justify-between gap-2 mb-1">
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                <FileText className="w-5 h-5 text-slate-500" /> Recent System Activity
              </h2>
              <p className="text-sm text-slate-500 mt-1">
                The latest events recorded by the platform — training runs, recognition
                sessions and administrative actions.
              </p>
            </div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wide shrink-0">Latest {Math.min(6, logs.length)}</span>
          </div>
          <div className="space-y-3 mt-4">
            {logs.slice(0, 6).map((log) => {
              const badge = log.action || log.level || log.module || "EVENT";
              const text = log.details || log.message || "";
              const when = log.timestamp || log.created_at;
              const isError = String(badge).toUpperCase().includes("ERROR");
              const isWarn = String(badge).toUpperCase().includes("WARN");
              return (
                <div key={log.id} className="flex items-start gap-3 text-sm">
                  <span
                    className={`mt-0.5 px-2 py-0.5 rounded text-[11px] font-bold shrink-0 ${
                      isError
                        ? "bg-rose-100 text-rose-700"
                        : isWarn
                          ? "bg-amber-100 text-amber-700"
                          : "bg-indigo-100 text-indigo-700"
                    }`}
                  >
                    {badge}
                  </span>
                  <div className="min-w-0">
                    <p className="text-slate-800 leading-snug">{text}</p>
                    <p className="text-xs text-slate-400 mt-0.5">
                      {log.actor ? `${log.actor} • ` : ""}{when ? new Date(when).toLocaleString() : ""}
                    </p>
                  </div>
                </div>
              );
            })}
            {logs.length === 0 && (
              <p className="text-sm text-slate-400 text-center py-6 leading-relaxed">
                No system activity has been recorded yet. Events will appear here as the
                platform is used.
              </p>
            )}
          </div>
        </div>
      </section>

      {/* ── Footer ──────────────────────────────────────────────── */}
      <p className="text-center text-xs text-slate-400 pb-2 leading-relaxed">
        Visora — AI Face Attendance Platform • Institutional records are stored securely in
        MongoDB Atlas and synchronized with this overview in real time.
      </p>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  description,
  bg,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  description: string;
  bg: string;
}) {
  return (
    <div className="bg-white rounded-3xl shadow-sm border border-slate-200 p-6">
      <div className="flex items-center justify-between">
        <div className={`p-3 rounded-2xl ${bg}`}>{icon}</div>
        <p className="text-4xl font-extrabold text-slate-900">{value}</p>
      </div>
      <p className="text-sm font-bold text-slate-800 mt-4">{label}</p>
      <p className="text-xs text-slate-500 mt-1 leading-relaxed">{description}</p>
    </div>
  );
}
