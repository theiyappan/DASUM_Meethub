import { useState, useEffect, useRef } from 'react';
import axios from 'axios';

export default function App() {
  const [view, setView] = useState('home');
  const [meetings, setMeetings] = useState([]);
  const [current, setCurrent] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [recordTime, setRecordTime] = useState(0);
  const [showModal, setShowModal] = useState(false);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(false);

  const recorderRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);

  // Fetch meetings
  const loadMeetings = async () => {
    setLoading(true);
    try {
      const { data } = await axios.get('http://localhost:8080/api/meetings');
      const sorted = data.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
      setMeetings(sorted);
      if (sorted.length && !current) setCurrent(sorted[0]);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  // Upload file
  const uploadFile = async (file) => {
    const fd = new FormData();
    fd.append('file', file);
    try {
      await axios.post('http://localhost:8080/api/meetings/upload', fd);
      loadMeetings();
      setShowModal(false);
    } catch (e) {
      alert('Upload failed');
    }
  };

  // Record audio
  const startRecord = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    const rec = new MediaRecorder(stream);
    recorderRef.current = rec;
    chunksRef.current = [];

    rec.ondataavailable = (e) => {
      if (e.data.size) chunksRef.current.push(e.data);
    };

    rec.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: 'audio/wav' });
      uploadFile(new File([blob], `meeting_${Date.now()}.wav`, { type: 'audio/wav' }));
      stream.getTracks().forEach(t => t.stop());
    };

    rec.start();
    setIsRecording(true);
    setRecordTime(0);
    timerRef.current = setInterval(() => setRecordTime(t => t + 1), 1000);
  };

  const stopRecord = () => {
    recorderRef.current?.stop();
    setIsRecording(false);
    clearInterval(timerRef.current);
  };

  const handleFileInput = (e) => {
    const file = e.target.files?.[0];
    if (file) uploadFile(file);
  };

  useEffect(() => {
    loadMeetings();
  }, []);

  const filtered = meetings.filter(m =>
    m.filename.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="h-screen flex flex-col bg-neutral-50">
      {/* Header */}
      <header className="bg-white border-b border-neutral-200 sticky top-0 z-40">
        <div className="max-w-[1600px] mx-auto px-8 h-14 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 bg-neutral-900 rounded-md flex items-center justify-center">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2.5">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3"/>
                </svg>
              </div>
              <h1 className="text-[15px] font-semibold text-neutral-900 tracking-tight">MeetHub</h1>
            </div>
            
            <nav className="flex gap-1 ml-6">
              <button
                onClick={() => setView('home')}
                className={`px-3 py-1.5 rounded-md text-[13px] font-medium transition-colors ${
                  view === 'home' 
                    ? 'bg-neutral-100 text-neutral-900' 
                    : 'text-neutral-600 hover:text-neutral-900 hover:bg-neutral-50'
                }`}
              >
                Home
              </button>
              <button
                onClick={() => setView('library')}
                className={`px-3 py-1.5 rounded-md text-[13px] font-medium transition-colors ${
                  view === 'library' 
                    ? 'bg-neutral-100 text-neutral-900' 
                    : 'text-neutral-600 hover:text-neutral-900 hover:bg-neutral-50'
                }`}
              >
                Library
              </button>
            </nav>
          </div>

          <button
            onClick={() => setShowModal(true)}
            className="bg-neutral-900 text-white px-4 py-1.5 rounded-md text-[13px] font-medium hover:bg-neutral-800 transition-colors flex items-center gap-2"
          >
            <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="3"/>
            </svg>
            New Recording
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto">
        {view === 'home' ? (
          <HomePage meetings={meetings.slice(0, 3)} setView={setView} />
        ) : (
          <LibraryView
            meetings={filtered}
            current={current}
            setCurrent={setCurrent}
            search={search}
            setSearch={setSearch}
            loading={loading}
          />
        )}
      </main>

      {/* Recording Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl w-full max-w-md border border-neutral-200 shadow-2xl">
            <div className="border-b border-neutral-200 px-6 py-4 flex items-center justify-between">
              <h2 className="text-[15px] font-semibold text-neutral-900">Record Meeting</h2>
              <button
                onClick={() => setShowModal(false)}
                className="text-neutral-400 hover:text-neutral-600 transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12"/>
                </svg>
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* Record Button */}
              <div className="flex flex-col items-center gap-4">
                <div className="relative">
                  {isRecording && (
                    <>
                      <div className="absolute inset-0 rounded-full bg-red-500/20 animate-ping"></div>
                      <div className="absolute -inset-2 rounded-full border-2 border-red-500/30 animate-pulse"></div>
                    </>
                  )}
                  <button
                    onClick={isRecording ? stopRecord : startRecord}
                    className={`relative w-20 h-20 rounded-full flex items-center justify-center transition-all ${
                      isRecording 
                        ? 'bg-red-500 hover:bg-red-600 shadow-lg shadow-red-500/30' 
                        : 'bg-neutral-900 hover:bg-neutral-800 shadow-lg'
                    }`}
                  >
                    {isRecording ? (
                      <div className="w-5 h-5 bg-white rounded-sm"></div>
                    ) : (
                      <div className="w-4 h-4 bg-red-500 rounded-full"></div>
                    )}
                  </button>
                </div>

                {/* Timer */}
                <div className="text-center">
                  <p className="text-2xl font-mono font-semibold text-neutral-900 tabular-nums">
                    {String(Math.floor(recordTime / 60)).padStart(2, '0')}:{String(recordTime % 60).padStart(2, '0')}
                  </p>
                  <p className="text-[13px] text-neutral-500 mt-1">
                    {isRecording ? 'Recording in progress' : 'Ready to record'}
                  </p>
                </div>
              </div>

              {/* Divider */}
              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-neutral-200"></div>
                </div>
                <div className="relative flex justify-center">
                  <span className="bg-white px-3 text-[13px] text-neutral-500">or upload file</span>
                </div>
              </div>

              {/* Upload */}
              <label className="block">
                <input type="file" accept="audio/*,video/*" onChange={handleFileInput} className="hidden" />
                <div className="border-2 border-dashed border-neutral-200 rounded-lg p-6 text-center cursor-pointer hover:border-neutral-300 hover:bg-neutral-50 transition-colors group">
                  <svg className="w-8 h-8 text-neutral-400 group-hover:text-neutral-500 mx-auto mb-2 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="1.5">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"/>
                  </svg>
                  <p className="text-[13px] font-medium text-neutral-600 group-hover:text-neutral-900 transition-colors">
                    Click to browse
                  </p>
                  <p className="text-[12px] text-neutral-500 mt-1">
                    MP3, WAV, MP4 up to 500MB
                  </p>
                </div>
              </label>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function HomePage({ meetings, setView }) {
  return (
    <div className="max-w-5xl mx-auto px-8 py-20 space-y-24">
      {/* Hero */}
      <section className="space-y-6">
        <div className="inline-flex items-center gap-2 bg-neutral-100 px-3 py-1.5 rounded-full">
          <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-[12px] font-medium text-neutral-700">AI-Powered Meeting Intelligence</span>
        </div>
        <h1 className="text-[56px] font-bold text-neutral-900 tracking-tight leading-[1.1]">
          Transform conversations<br/>into actionable insights
        </h1>
        <p className="text-[17px] text-neutral-600 max-w-2xl leading-relaxed">
          Record meetings, upload audio files, or integrate with your tools. Get instant transcripts, 
          AI-generated summaries, and automated action items—all in one intelligent workspace.
        </p>
        <div className="flex items-center gap-3 pt-2">
          <button
            onClick={() => setView('library')}
            className="bg-neutral-900 text-white px-5 py-2.5 rounded-lg text-[14px] font-medium hover:bg-neutral-800 transition-colors"
          >
            Get Started
          </button>
        </div>
      </section>

      {/* Stats */}
      <section className="grid grid-cols-3 gap-8">
        {[
          { label: 'Hours Saved', value: '2,400+', desc: 'Time saved across teams' },
          { label: 'Meetings Processed', value: '15K+', desc: 'And growing daily' },
          { label: 'Accuracy Rate', value: '98.5%', desc: 'Speaker identification' }
        ].map((stat, i) => (
          <div key={i} className="border border-neutral-200 rounded-xl p-6 bg-white hover:shadow-sm transition-shadow">
            <p className="text-[13px] text-neutral-600 mb-1">{stat.label}</p>
            <p className="text-[32px] font-bold text-neutral-900 tabular-nums">{stat.value}</p>
            <p className="text-[12px] text-neutral-500 mt-1">{stat.desc}</p>
          </div>
        ))}
      </section>

      {/* How It Works */}
      <section className="space-y-8">
        <h2 className="text-[32px] font-bold text-neutral-900 tracking-tight">How it works</h2>
        <div className="grid grid-cols-3 gap-6">
          {[
            { 
              icon: (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"/>
                </svg>
              ),
              title: 'Capture', 
              desc: 'Record live or upload audio/video files from any source'
            },
            { 
              icon: (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                </svg>
              ),
              title: 'Process', 
              desc: 'AI transcribes, identifies speakers, and extracts key moments' 
            },
            { 
              icon: (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                </svg>
              ),
              title: 'Deliver', 
              desc: 'Get searchable transcripts, summaries, and action items instantly' 
            }
          ].map((step, i) => (
            <div key={i} className="relative">
              <div className="border border-neutral-200 rounded-xl p-6 bg-white hover:border-neutral-300 transition-colors">
                <div className="w-10 h-10 bg-neutral-900 text-white rounded-lg flex items-center justify-center mb-4">
                  {step.icon}
                </div>
                <h3 className="text-[15px] font-semibold text-neutral-900 mb-2">{step.title}</h3>
                <p className="text-[13px] text-neutral-600 leading-relaxed">{step.desc}</p>
              </div>
              {i < 2 && (
                <div className="absolute top-1/2 -right-3 w-6 h-px bg-neutral-200 hidden xl:block"></div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* Recent Meetings */}
      {meetings.length > 0 && (
        <section className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-[24px] font-bold text-neutral-900 tracking-tight">Recent activity</h2>
            <button 
              onClick={() => setView('library')}
              className="text-[13px] font-medium text-neutral-600 hover:text-neutral-900 transition-colors flex items-center gap-1"
            >
              View all
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7"/>
              </svg>
            </button>
          </div>
          <div className="space-y-3">
            {meetings.map(m => (
              <div key={m.id} className="bg-white border border-neutral-200 rounded-lg p-5 hover:border-neutral-300 transition-all group cursor-pointer">
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-[14px] font-medium text-neutral-900 truncate group-hover:text-neutral-700 transition-colors">
                      {m.filename}
                    </h3>
                    <p className="text-[13px] text-neutral-600 mt-2 line-clamp-2 leading-relaxed">
                      {m.summary}
                    </p>
                  </div>
                  <span className="text-[12px] text-neutral-500 ml-4 shrink-0">
                    {new Date(m.createdAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Before/After Comparison */}
      <section className="space-y-6">
        <h2 className="text-[32px] font-bold text-neutral-900 tracking-tight">From chaos to clarity</h2>
        <div className="grid grid-cols-2 gap-4">
          <div className="border border-neutral-200 rounded-xl overflow-hidden">
            <div className="bg-neutral-100 px-4 py-2.5 border-b border-neutral-200">
              <p className="text-[12px] font-medium text-neutral-600">Raw Transcript</p>
            </div>
            <div className="p-5 bg-white">
              <div className="text-[13px] text-neutral-600 space-y-3 font-mono leading-relaxed">
                <div><span className="text-neutral-900 font-semibold">Speaker 1:</span> um yeah so like we should probably uh you know look at the quarterly metrics right</div>
                <div><span className="text-neutral-900 font-semibold">Speaker 2:</span> uh huh yeah definitely maybe we can um analyze the data</div>
                <div><span className="text-neutral-900 font-semibold">Speaker 1:</span> right right so um let's schedule that</div>
              </div>
            </div>
          </div>
          
          <div className="border border-neutral-900 rounded-xl overflow-hidden">
            <div className="bg-neutral-900 px-4 py-2.5">
              <p className="text-[12px] font-medium text-white">AI Summary</p>
            </div>
            <div className="p-5 bg-neutral-50">
              <div className="space-y-4">
                <div>
                  <p className="text-[11px] font-semibold text-neutral-500 mb-2 uppercase tracking-wide">Summary</p>
                  <p className="text-[13px] text-neutral-900 leading-relaxed">
                    Team agreed to review quarterly performance metrics and schedule data analysis session.
                  </p>
                </div>
                <div>
                  <p className="text-[11px] font-semibold text-neutral-500 mb-2 uppercase tracking-wide">Action Items</p>
                  <div className="space-y-1.5">
                    <div className="flex items-start gap-2">
                      <div className="w-1 h-1 bg-neutral-900 rounded-full mt-1.5"></div>
                      <p className="text-[13px] text-neutral-700">Schedule quarterly metrics review</p>
                    </div>
                    <div className="flex items-start gap-2">
                      <div className="w-1 h-1 bg-neutral-900 rounded-full mt-1.5"></div>
                      <p className="text-[13px] text-neutral-700">Prepare data analysis presentation</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

function LibraryView({ meetings, current, setCurrent, search, setSearch, loading }) {
  return (
    <div className="flex h-full">
      {/* Sidebar */}
      <div className="w-72 bg-white border-r border-neutral-200 flex flex-col">
        <div className="p-4 border-b border-neutral-200">
          <div className="relative">
            <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            <input
              placeholder="Search meetings..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2 border border-neutral-200 rounded-lg text-[13px] focus:outline-none focus:border-neutral-900 bg-neutral-50 placeholder:text-neutral-500"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-1">
          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="w-5 h-5 border-2 border-neutral-200 border-t-neutral-900 rounded-full animate-spin"></div>
            </div>
          ) : meetings.length === 0 ? (
            <div className="text-center py-8 px-4">
              <svg className="w-10 h-10 text-neutral-300 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="1.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M20.25 7.5l-.625 10.632a2.25 2.25 0 01-2.247 2.118H6.622a2.25 2.25 0 01-2.247-2.118L3.75 7.5m6 4.125l2.25 2.25m0 0l2.25 2.25M12 13.875l2.25-2.25M12 13.875l-2.25 2.25M3.375 7.5h17.25c.621 0 1.125-.504 1.125-1.125v-1.5c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125z"/>
              </svg>
              <p className="text-[13px] text-neutral-500">No meetings found</p>
            </div>
          ) : (
            meetings.map(m => (
              <button
                key={m.id}
                onClick={() => setCurrent(m)}
                className={`w-full text-left p-3 rounded-lg text-[13px] transition-all ${
                  current?.id === m.id
                    ? 'bg-neutral-100 border border-neutral-200'
                    : 'hover:bg-neutral-50 border border-transparent'
                }`}
              >
                <p className="font-medium text-neutral-900 truncate mb-1">{m.filename}</p>
                <p className="text-[12px] text-neutral-500">
                  {new Date(m.createdAt).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                </p>
              </button>
            ))
          )}
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 flex flex-col bg-neutral-50">
        {current ? (
          <>
            <div className="bg-white border-b border-neutral-200 px-8 py-6">
              <div className="max-w-4xl">
                <h1 className="text-[24px] font-bold text-neutral-900 mb-2">{current.filename}</h1>
                <div className="flex items-center gap-4 text-[13px] text-neutral-600">
                  <div className="flex items-center gap-1.5">
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                    </svg>
                    {new Date(current.createdAt).toLocaleDateString('en-US', {
                      month: 'long',
                      day: 'numeric',
                      year: 'numeric'
                    })}
                  </div>
                </div>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-8">
              <div className="max-w-4xl mx-auto space-y-6">
                {/* Summary */}
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <svg className="w-4 h-4 text-neutral-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                    </svg>
                    <h2 className="text-[15px] font-semibold text-neutral-900">Summary & Actions</h2>
                  </div>
                  <div className="bg-white rounded-lg p-6 border border-neutral-200">
                    <p className="text-[14px] text-neutral-700 leading-relaxed whitespace-pre-wrap">{current.summary}</p>
                  </div>
                </div>

                {/* Transcript */}
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <svg className="w-4 h-4 text-neutral-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="2">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/>
                    </svg>
                    <h2 className="text-[15px] font-semibold text-neutral-900">Full Transcript</h2>
                  </div>
                  <div className="bg-white rounded-lg p-6 border border-neutral-200 space-y-4">
                    {current.rawTranscript.split(/(<SPEAKER_\d+>)/).map((part, i) => {
                      if (part.startsWith('<SPEAKER_')) {
                        const speakerNum = part.match(/\d+/)[0];
                        const colors = ['text-blue-600', 'text-purple-600', 'text-green-600', 'text-orange-600'];
                        const colorClass = colors[parseInt(speakerNum) % colors.length];
                        return (
                          <div key={i} className={`text-[12px] font-semibold ${colorClass} mt-4 first:mt-0 flex items-center gap-2`}>
                            <div className={`w-2 h-2 ${colorClass.replace('text-', 'bg-')} rounded-full`}></div>
                            SPEAKER {speakerNum}
                          </div>
                        );
                      }
                      if (part.trim()) {
                        return (
                          <p key={i} className="text-[14px] text-neutral-700 leading-relaxed pl-4">
                            {part.trim()}
                          </p>
                        );
                      }
                      return null;
                    })}
                  </div>
                </div>
              </div>
            </div>
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center max-w-sm px-4">
              <div className="w-16 h-16 bg-neutral-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-neutral-400" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth="1.5">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"/>
                </svg>
              </div>
              <p className="text-[14px] font-medium text-neutral-900 mb-1">No meeting selected</p>
              <p className="text-[13px] text-neutral-500">Choose a meeting from the sidebar to view details</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}