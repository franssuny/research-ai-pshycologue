# crew_runner.py
from textwrap import dedent
from typing import List

from crewai import Task, Crew, Process
from sqlalchemy.orm import Session

from database import Message
from agents import listener_agent, health_info_agent, coach_agent


def format_history_for_prompt(messages: List[Message], max_turns: int = 10) -> str:
    # ambil max_turns terakhir, urut dari paling lama ke terbaru
    msgs = sorted(messages, key=lambda m: m.created_at)[-max_turns:]
    lines = []
    for m in msgs:
        who = "Kamu" if m.role == "user" else f"Asisten ({m.agent or 'crew'})"
        lines.append(f"{who}: {m.content}")
    return "\n".join(lines) if lines else "Belum ada percakapan sebelumnya."


def run_crew_session(
    db: Session,
    session_id,
    user_message: str,
) -> str:
    # 1. ambil riwayat dari DB (SYNC)
    history_msgs: List[Message] = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    # 2. format jadi teks untuk prompt
    history_text = format_history_for_prompt(history_msgs)

    # 3. Definisikan tasks

    # Listener
    listener_task = Task(
        description=dedent(f"""
            Kamu akan bicara dalam bahasa Indonesia yang hangat dan santai.

            RIWAYAT SINGKAT:
            {history_text}

            CURHAT TERBARU:
            {user_message}

            TUGASMU:
            1. Validasi perasaan user.
            2. Rangkum apa yang kamu tangkap tentang emosi & kekhawatiran utama.
            3. Ajukan 2-3 pertanyaan lanjutan yang pelan dan tidak menghakimi.
            4. Fokus membuat user merasa aman dulu, bukan solusi teknis.

            Jangan diagnosis medis / gangguan mental.
        """),
        expected_output="Paragraf empatik + rangkuman perasaan + beberapa pertanyaan lanjutan.",
        agent=listener_agent,
    )

    # Health Info
    health_info_task = Task(
        description=dedent(f"""
            Berdasarkan RIWAYAT percakapan dan curhatan user,
            jelaskan konteks kesehatan yang relevan.

            RIWAYAT:
            {history_text}

            CURHAT TERBARU:
            {user_message}

            Fokus:
            - Jelaskan hubungan emosi, stres, tidur, dan kesehatan (tensi, dll) jika relevan.
            - Jelaskan dengan sederhana, jangan menakut-nakuti.
            - Berikan 1-3 poin edukasi ringan.

            Larangan:
            - Jangan diagnosis.
            - Jangan menyarankan ubah dosis obat.
            - Tambahkan kalimat: "Ini informasi umum, bukan pengganti konsultasi dokter."
        """),
        expected_output="Penjelasan kesehatan singkat yang menenangkan + disclaimer.",
        agent=health_info_agent,
    )

    # Coach
    coach_task = Task(
        description=dedent(f"""
            Berdasarkan RIWAYAT dan curhat user,
            buat rencana kecil dan realistis.

            RIWAYAT:
            {history_text}

            CURHAT TERBARU:
            {user_message}

            TUGASMU:
            - Buat 2-4 langkah kecil yang bisa dilakukan user dalam 24 jam ke depan.
            - Sesuaikan untuk orang yang mungkin obesitas, hipertensi, cemas.
            - Jelaskan dengan bahasa santai dan realistis.

            Tutup dengan 1 kalimat penguat, misalnya:
            "Pelan-pelan aja, yang penting kamu sudah mulai peduli sama diri sendiri."
        """),
        expected_output="List pendek langkah kecil + kalimat penguat.",
        agent=coach_agent,
    )

    # 4. Crew (SYNC)
    crew = Crew(
        agents=[listener_agent, health_info_agent, coach_agent],
        tasks=[listener_task, health_info_task, coach_task],
        process=Process.sequential,
        verbose=False,
    )

    # kickoff() itu SYNC, jangan di-await
    result = crew.kickoff()

    # result kadang bisa object, kadang string; kita paksa string aja
    return str(result)