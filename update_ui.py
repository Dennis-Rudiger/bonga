import os

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bonga - Swahili/Sheng STT & TTS</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        body { 
            font-family: 'Poppins', sans-serif; 
        }
        .bg-animated {
            background: linear-gradient(-45deg, #e0e7ff, #f3e8ff, #ccfbf1);
            background-size: 400% 400%;
            animation: gradientBG 15s ease infinite;
        }
        @keyframes gradientBG {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .glass {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.3);
        }
        .fade-in { animation: fadeIn 0.5s ease-out forwards; }
        @keyframes fadeIn {
            0% { opacity: 0; transform: translateY(10px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
    </style>
</head>
<body class="bg-animated min-h-screen text-gray-800 flex flex-col justify-center py-10 selection:bg-indigo-300 selection:text-indigo-900">

<div class="max-w-4xl w-full mx-auto px-4 sm:px-6 duration-500 ease-in-out">
    <div class="text-center mb-10 fade-in" style="animation-delay: 0.1s">
        <div class="inline-flex items-center justify-center p-3 bg-white/50 rounded-full mb-4 shadow-sm backdrop-blur-md">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 text-indigo-600 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
            </svg>
            <h1 class="text-4xl sm:text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-indigo-700 to-purple-600 tracking-tight">Bonga UI</h1>
        </div>
        <p class="text-lg text-gray-700 font-medium max-w-2xl mx-auto drop-shadow-sm">Experience local-first, blazing fast Swahili & Sheng AI speech models directly in your browser.</p>
    </div>

    <div class="glass rounded-[2rem] shadow-[0_8px_30px_rgb(0,0,0,0.08)] overflow-hidden fade-in relative" style="animation-delay: 0.2s">
        
        <div class="flex border-b border-gray-200/50 bg-white/40">
            <button id="tab-tts" class="w-1/2 py-5 px-6 text-center text-indigo-700 bg-white border-b-4 border-indigo-500 font-bold focus:outline-none transition-all flex items-center justify-center gap-2 text-lg shadow-[0_-2px_10px_rgba(0,0,0,0.02)]" onclick="switchTab('tts')">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path></svg>
                Text to Speech
            </button>
            <button id="tab-stt" class="w-1/2 py-5 px-6 text-center text-gray-500 hover:text-purple-600 hover:bg-white/60 border-b-4 border-transparent font-medium focus:outline-none transition-all flex items-center justify-center gap-2 text-lg" onclick="switchTab('stt')">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"></path></svg>
                Speech to Text
            </button>
        </div>

        <!-- TTS Section -->
        <div id="content-tts" class="p-8 sm:p-10 fade-in">
            <h2 class="text-2xl font-bold mb-6 text-gray-800 flex items-center gap-3">
                Synthesize Swahili
                <span class="bg-indigo-100 text-indigo-700 text-xs px-3 py-1 rounded-full font-bold shadow-sm">Fast</span>
            </h2>
            <div class="mb-6 group">
                <textarea id="tts-input" rows="4" class="w-full p-5 bg-white/70 border-2 border-indigo-50 rounded-2xl focus:bg-white focus:border-indigo-400 focus:ring-4 focus:ring-indigo-400/20 focus:outline-none text-lg transition-all duration-300 shadow-sm resize-none" placeholder="Type Swahili or Sheng text here... (e.g. Hujambo! Karibu kwenye mradi wa Bonga)"></textarea>
            </div>
            
            <button onclick="runTTS()" class="w-full sm:w-auto bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-8 py-3.5 rounded-xl font-bold shadow-lg shadow-indigo-500/30 hover:shadow-indigo-500/50 hover:-translate-y-0.5 active:translate-y-0 transition-all duration-200 flex items-center justify-center gap-2 text-lg">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                Generate Audio
            </button>
            
            <div id="tts-result" class="mt-8 hidden fade-in">
                <div class="p-6 bg-white rounded-2xl border border-indigo-100 shadow-sm relative overflow-hidden">
                    <div class="absolute top-0 left-0 w-1.5 h-full bg-gradient-to-b from-indigo-500 to-purple-500"></div>
                    <p class="text-sm uppercase tracking-wider text-indigo-500 font-bold mb-3 pl-2">Generated Result</p>
                    <audio id="tts-audio" controls class="w-full h-12 rounded-lg"></audio>
                </div>
            </div>
            
            <div id="tts-loading" class="mt-8 hidden fade-in">
                <div class="flex items-center justify-center p-6 bg-indigo-50/50 rounded-2xl border border-indigo-100 text-indigo-700 font-medium shadow-inner">
                    <svg class="animate-spin -ml-1 mr-3 h-6 w-6 text-indigo-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
                    </svg>
                    Synthesizing your audio... please wait.
                </div>
            </div>
        </div>

        <!-- STT Section -->
        <div id="content-stt" class="p-8 sm:p-10 hidden fade-in">
            <h2 class="text-2xl font-bold mb-6 text-gray-800 flex items-center gap-3">
                Transcribe Audio
                <span class="bg-purple-100 text-purple-700 text-xs px-3 py-1 rounded-full font-bold shadow-sm">Accurate</span>
            </h2>
            
            <div class="relative border-2 border-dashed border-indigo-200 rounded-2xl p-10 text-center bg-white/50 hover:bg-indigo-50/80 hover:border-indigo-400 transition-all duration-300 group cursor-pointer shadow-sm">
                <input type="file" id="stt-file" accept="audio/*" class="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" onchange="updateFileLabel()">
                <div class="pointer-events-none flex flex-col items-center">
                    <div class="w-16 h-16 bg-purple-100 text-purple-600 rounded-full flex items-center justify-center mb-4 group-hover:scale-110 group-hover:bg-purple-200 transition-all duration-300 shadow-sm">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                        </svg>
                    </div>
                    <h3 class="text-lg font-bold text-gray-800 mb-1">Click or drag an audio file</h3>
                    <p id="stt-file-name" class="text-sm text-gray-500 font-medium">Supports WAV, MP3, M4A</p>
                </div>
            </div>
            
            <div class="mt-8">
                <button onclick="runSTT()" class="w-full sm:w-auto bg-gradient-to-r from-purple-600 to-indigo-600 text-white px-8 py-3.5 rounded-xl font-bold shadow-lg shadow-purple-500/30 hover:shadow-purple-500/50 hover:-translate-y-0.5 active:translate-y-0 transition-all duration-200 flex items-center justify-center gap-2 text-lg">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                    </svg>
                    Start Transcription
                </button>
            </div>

            <div id="stt-loading" class="mt-8 hidden fade-in">
                <div class="flex items-center justify-center p-6 bg-purple-50/50 rounded-2xl border border-purple-100 text-purple-700 font-medium shadow-inner">
                    <svg class="animate-spin -ml-1 mr-3 h-6 w-6 text-purple-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path>
                    </svg>
                    Transcribing your audio... Processing may take a moment.
                </div>
            </div>

            <div id="stt-result-container" class="mt-8 hidden fade-in relative">
                <div class="absolute top-4 right-4 z-10">
                    <button onclick="copyToClipboard()" class="text-gray-400 hover:text-purple-600 hover:bg-purple-50 p-2 rounded-lg transition-colors" title="Copy transcript">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path></svg>
                    </button>
                </div>
                <div class="p-6 pt-7 bg-white border border-gray-100 rounded-2xl shadow-inner min-h-[120px] relative overflow-hidden">
                    <div class="absolute top-0 left-0 w-1.5 h-full bg-gradient-to-b from-purple-500 to-indigo-500"></div>
                    <p class="text-sm uppercase tracking-wider text-purple-500 font-bold mb-3 pl-2">Transcription Final</p>
                    <div id="stt-result" class="text-lg text-gray-800 break-words w-full pl-2"></div>
                </div>
            </div>
        </div>

    </div>
    
    <div class="mt-10 text-center fade-in" style="animation-delay: 0.3s">
        <p class="text-indigo-900/60 text-sm font-semibold tracking-wide drop-shadow-sm">
            Built with ⚡ using Offline Models & FastApi • &copy; Bonga AI
        </p>
    </div>
</div>

<script>
    const activeTabClassesTTS = "w-1/2 py-5 px-6 text-center text-indigo-700 bg-white border-b-4 border-indigo-500 font-bold focus:outline-none transition-all flex items-center justify-center gap-2 text-lg shadow-[0_-2px_10px_rgba(0,0,0,0.02)]";
    const activeTabClassesSTT = "w-1/2 py-5 px-6 text-center text-purple-700 bg-white border-b-4 border-purple-500 font-bold focus:outline-none transition-all flex items-center justify-center gap-2 text-lg shadow-[0_-2px_10px_rgba(0,0,0,0.02)]";
    const inactiveTabClasses = "w-1/2 py-5 px-6 text-center text-gray-500 hover:text-indigo-600 hover:bg-white/60 border-b-4 border-transparent font-medium focus:outline-none transition-all flex items-center justify-center gap-2 text-lg";

    function switchTab(tab) {
        const ttsBtn = document.getElementById('tab-tts');
        const sttBtn = document.getElementById('tab-stt');
        const ttsContent = document.getElementById('content-tts');
        const sttContent = document.getElementById('content-stt');

        if (tab === 'tts') {
            ttsBtn.className = activeTabClassesTTS;
            sttBtn.className = inactiveTabClasses;
            ttsContent.style.display = 'block';
            sttContent.style.display = 'none';
        } else {
            sttBtn.className = activeTabClassesSTT;
            ttsBtn.className = inactiveTabClasses;
            sttContent.style.display = 'block';
            ttsContent.style.display = 'none';
        }
    }

    function updateFileLabel() {
        const fileInput = document.getElementById('stt-file');
        const fileNamePara = document.getElementById('stt-file-name');
        if (fileInput.files.length > 0) {
            fileNamePara.innerHTML = `<span class="text-purple-600 font-bold">${fileInput.files[0].name}</span>`;
        } else {
            fileNamePara.textContent = "Supports WAV, MP3, M4A";
        }
    }

    async function copyToClipboard() {
        const text = document.getElementById('stt-result').innerText;
        if (text) {
            try {
                await navigator.clipboard.writeText(text);
                alert('Copied to clipboard!');
            } catch(e) {
                const ta = document.createElement("textarea");
                ta.value = text;
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
                alert('Copied to clipboard!');
            }
        }
    }

    async function runTTS() {
        const text = document.getElementById('tts-input').value.trim();
        if (!text) {
            alert('Tafadhali ingiza maandishi (Please enter some text).');
            return;
        }

        const btn = document.querySelector('#content-tts button');
        const loading = document.getElementById('tts-loading');
        const resultDiv = document.getElementById('tts-result');
        const audio = document.getElementById('tts-audio');

        btn.disabled = true;
        btn.classList.add('opacity-70', 'cursor-not-allowed', 'scale-95');
        loading.style.display = 'block';
        resultDiv.style.display = 'none';

        try {
            const formData = new FormData();
            formData.append('text', text);

            const response = await fetch('/api/tts', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error("Synthesis failed");
            }

            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            audio.src = url;
            
            resultDiv.style.display = 'block';
            audio.play();

        } catch (err) {
            alert("Error: " + err.message);
        } finally {
            btn.disabled = false;
            btn.classList.remove('opacity-70', 'cursor-not-allowed', 'scale-95');
            loading.style.display = 'none';
        }
    }

    async function runSTT() {
        const fileInput = document.getElementById('stt-file');
        if (fileInput.files.length === 0) {
            alert('Tafadhali chagua faili la sauti (Please select an audio file).');
            return;
        }

        const file = fileInput.files[0];
        const btn = document.querySelector('#content-stt button');
        const loading = document.getElementById('stt-loading');
        const resultContainer = document.getElementById('stt-result-container');
        const resultText = document.getElementById('stt-result');

        btn.disabled = true;
        btn.classList.add('opacity-70', 'cursor-not-allowed', 'scale-95');
        loading.style.display = 'block';
        resultContainer.style.display = 'none';
        resultText.textContent = '';

        try {
            const formData = new FormData();
            formData.append('audio', file);

            const response = await fetch('/api/stt', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errJson = await response.json();
                throw new Error(errJson.detail || "Transcription failed");
            }

            const data = await response.json();
            resultText.textContent = data.text;
            resultContainer.style.display = 'block';

        } catch (err) {
            alert("Error: " + err.message);
        } finally {
            btn.disabled = false;
            btn.classList.remove('opacity-70', 'cursor-not-allowed', 'scale-95');
            loading.style.display = 'none';
        }
    }
</script>
</body>
</html>"""

with open("static/index.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Updated index.html successfully!")
