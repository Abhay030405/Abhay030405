<p align="center">
  <a href="https://abhay.si"><img width="100%" alt="Abhay Agarwal. Software Engineer and AI Engineer. I build agentic AI systems, and the evaluations that prove they work." src="assets/hero.svg" /></a>
</p>

<p align="center">
  <a href="https://abhay.si"><img height="40" alt="Portfolio: abhay.si" src="assets/btn-portfolio.svg" /></a>&nbsp;
  <a href="https://www.linkedin.com/in/abhay-agarwal-mnnit"><img height="40" alt="LinkedIn" src="assets/btn-linkedin.svg" /></a>&nbsp;
  <a href="https://github.com/Abhay030405"><img height="40" alt="GitHub" src="assets/btn-github.svg" /></a>&nbsp;
  <a href="mailto:itsabhay@abhay.si"><img height="40" alt="Email: itsabhay@abhay.si" src="assets/btn-email.svg" /></a>
</p>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-about-dark.svg" />
  <img width="100%" alt="01 · About" src="assets/h-about-light.svg" />
</picture>

<img align="right" width="44%" alt="about.yaml: Abhay Agarwal, Software Engineer and AI Engineer, MNNIT Allahabad, focused on agentic AI, LLMs, RAG and LLM evaluation" src="assets/about.svg" />

I'm an engineering undergraduate at **MNNIT Allahabad** (B.Tech, Electrical Engineering, 2024 – present), working across **software engineering and artificial intelligence**.

Most of what I build is *agentic*: LLMs that plan, call tools, retrieve context and act, wrapped in the engineering that makes them trustworthy, such as model routing, failover, permission gates and tests.

What I care about most is **measurement**. When I build a model-driven system, I also build the harness that proves whether it works, using planted ground truth, repeat-run consistency and adversarial checks.

<br clear="right" />

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-experience-dark.svg" />
  <img width="100%" alt="02 · Experience" src="assets/h-experience-light.svg" />
</picture>

<a href="https://employlabs.ai/"><img width="100%" alt="Software Engineer Intern (Backend + AI Systems) at EmployLabs, Mar 2026 to Jul 2026, remote. 10 async agentic tools, 15 synthetic personas, 97% scoring consistency, scorer leakage caught in 2 of 6 properties." src="assets/experience.svg" /></a>

<details>
<summary><sub>Read as text</sub></summary>
<br />

<table>
  <tr>
    <td width="170" valign="top">
      <sub>MAR 2026 → JUL 2026</sub><br />
      <a href="https://employlabs.ai/"><b>EmployLabs</b></a><br />
      <sub>Remote</sub>
    </td>
    <td valign="top">
      <b>Software Engineer Intern</b> &nbsp;<sub>Backend + AI Systems</sub>
      <ul>
        <li>Shipped a <b>multi-agent HR Copilot</b> backend in Python on the Anthropic API: an intent-parsing orchestrator, <b>10 async agentic tools</b>, and conversation-driven state management with a regex fallback.</li>
        <li>Built the <b>RAG memory pipeline</b> for the Zia voice agent, with Qdrant vector search, a multi-stage relationship tracker and a Hinglish language calibrator for per-candidate personalization.</li>
        <li>Designed a <b>synthetic ground-truth evaluation framework</b> with 15 controlled personas to validate an autonomous LLM interview scorer, reaching <b>97% consistency</b> across repeated scoring runs.</li>
        <li>Built a three-gate <b>validation harness</b> with structural bias tests that isolate cost, communication and competence signals, which detected scorer leakage in <b>2 of 6 properties</b>.</li>
      </ul>
      <sub><code>Python</code> <code>Anthropic API</code> <code>Multi-agent</code> <code>Qdrant</code> <code>RAG</code> <code>LLM evaluation</code></sub>
    </td>
  </tr>
</table>

</details>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-projects-dark.svg" />
  <img width="100%" alt="03 · Featured Projects" src="assets/h-projects-light.svg" />
</picture>

<a href="https://github.com/Abhay030405/Orbi-voice-agent-inside-your-PC"><img width="100%" alt="Orbi: hands-free voice and gesture control of Windows. Claude Haiku/Sonnet router with offline fine-tuned Gemma 3 fallback, 70+ permission-gated tools, 145 unit tests, about 0.4% of one CPU core at idle." src="assets/project-orbi.svg" /></a>

<a href="https://github.com/Abhay030405/moon-vscode-extension"><img width="100%" alt="Moon: a VS Code coding agent that applies multi-file edits only after per-hunk review. MCP tools on TrueForge, Claude to DeepSeek failover under 0.5 s, 14/14 prompt-injection attacks blocked, 154 unit tests." src="assets/project-moon.svg" /></a>

<a href="https://github.com/Abhay030405/Talnex-HACKIIITD"><img width="100%" alt="TalNex, HackIIITD Top 4 of 7,000+: an agent that verifies project claims by driving the live app through TinyFish and capturing screenshot proof. Evaluated on six planted test apps with 2-of-3 repeat-run agreement." src="assets/project-talnex.svg" /></a>

<details>
<summary><sub>Read as text</sub></summary>
<br />

<table>
  <tr>
    <td width="34%" valign="top">
      <a href="https://github.com/Abhay030405/Orbi-voice-agent-inside-your-PC"><b>Orbi</b></a><br />
      <sub>Hands-free voice and gesture control of Windows for people who cannot use a keyboard or mouse.</sub><br /><br />
      <img height="30" alt="TypeScript, Electron, Node.js" src="https://skillicons.dev/icons?i=ts,electron,nodejs" /><br />
      <sub>Claude API · MediaPipe · Gemma 3</sub>
    </td>
    <td valign="top">
      <ul>
        <li><b>Claude Haiku/Sonnet model router</b> with tool use and prompt caching, falling back offline to a <b>fine-tuned Gemma 3 270M</b>.</li>
        <li><b>70+ permission-gated tools</b>, local secret masking and outbound logging. Wake word, speech and hand gestures run on-device, so no audio or video leaves the PC.</li>
        <li><b>145 unit tests</b> plus chaos tests for exactly-once actions, a 90% accuracy gate on a held-out command set, and about <b>0.4% of one CPU core</b> used while idle.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="34%" valign="top">
      <a href="https://github.com/Abhay030405/moon-vscode-extension"><b>Moon</b></a><br />
      <sub>A VS Code coding agent that edits across files and applies changes only after your review.</sub><br /><br />
      <img height="30" alt="TypeScript, VS Code, Node.js" src="https://skillicons.dev/icons?i=ts,vscode,nodejs" /><br />
      <sub>MCP · tree-sitter · Claude · DeepSeek</sub>
    </td>
    <td valign="top">
      <ul>
        <li>Plans multi-file changes in a hidden repo copy and shows <b>per-hunk diffs</b>, so every change is accepted or undone before anything is written.</li>
        <li>Editor abilities exposed as <b>MCP tools</b> on TrueForge, with a tree-sitter <b>project map</b> under a token budget, a scout subagent, resumable memory, and <b>Claude → DeepSeek failover in 0.08–0.46 s</b>.</li>
        <li><b>14/14 prompt-injection attacks blocked</b> on both models, 10/10 held-out retrieval requests, 6/6 cancel scenarios and <b>154 unit tests</b>.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="34%" valign="top">
      <a href="https://github.com/Abhay030405/Talnex-HACKIIITD"><b>TalNex</b></a> &nbsp;<sub>HackIIITD · Top 4</sub><br />
      <sub>Verifies project claims by clicking through the live app and capturing proof.</sub><br /><br />
      <img height="30" alt="Python, Go, Next.js, PostgreSQL, Docker" src="https://skillicons.dev/icons?i=python,go,nextjs,postgres,docker" /><br />
      <sub>TinyFish · OpenRouter · Azure AI Foundry</sub>
    </td>
    <td valign="top">
      <ul>
        <li>An <b>LLM agent</b> that extracts claims from demo videos and resumes, generates test plans and drives the live web app through TinyFish.</li>
        <li><b>Second-model verification</b>, prompt-injection defenses, low-temperature scoring and per-request cost logging across OpenRouter and Azure AI Foundry models.</li>
        <li>Evaluated on <b>six planted test apps</b> with known answers, enforcing repeat-run stability (2-of-3 agreement, scores within 10 points). Every verdict is backed by a screenshot proof card.</li>
      </ul>
    </td>
  </tr>
</table>

</details>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-skills-dark.svg" />
  <img width="100%" alt="04 · Technical Skills" src="assets/h-skills-light.svg" />
</picture>

<table>
  <tr>
    <td width="150"><b>Languages</b></td>
    <td><img height="36" alt="Python, TypeScript, JavaScript, Java" src="https://skillicons.dev/icons?i=python,ts,js,java" /></td>
  </tr>
  <tr>
    <td><b>Backend</b></td>
    <td><img height="36" alt="FastAPI, Node.js, Electron" src="https://skillicons.dev/icons?i=fastapi,nodejs,electron" /></td>
  </tr>
  <tr>
    <td><b>AI / ML</b></td>
    <td>
      <img height="36" alt="PyTorch, scikit-learn" src="https://skillicons.dev/icons?i=pytorch,sklearn" /><br />
      <sub>LangGraph · LangChain · MCP · RAG · Claude API · OpenRouter · Ollama · LangSmith · RAGAS</sub>
    </td>
  </tr>
  <tr>
    <td><b>Databases</b></td>
    <td>
      <img height="36" alt="PostgreSQL, MongoDB, MySQL, SQLite" src="https://skillicons.dev/icons?i=postgres,mongodb,mysql,sqlite" /><br />
      <sub>Qdrant (vector) · Neo4j (graph)</sub>
    </td>
  </tr>
  <tr>
    <td><b>Cloud & DevOps</b></td>
    <td>
      <img height="36" alt="Docker, Azure" src="https://skillicons.dev/icons?i=docker,azure" /><br />
      <sub>Azure AI Foundry · cloud-hosted LLM deployments</sub>
    </td>
  </tr>
  <tr>
    <td><b>Tools</b></td>
    <td><img height="36" alt="Git, GitHub, VS Code" src="https://skillicons.dev/icons?i=git,github,vscode" /></td>
  </tr>
</table>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-achievements-dark.svg" />
  <img width="100%" alt="05 · Achievements" src="assets/h-achievements-light.svg" />
</picture>

| Result | Event | Organiser |
| :-- | :-- | :-- |
| **Top 4 Finalist** of 7,000+ participants | HackIIITD Hackathon, with TalNex | IIIT Delhi |
| **Winner** | Codesangam 2026 | CC Club, MNNIT |
| **Winner** | Codesangam 2025, Logical Rhythms (ML event) | CC Club, MNNIT |
| **First Runner-up** | HACKATRON, Infotsav | IIITM Gwalior |
| **Winner** | Robowars, BotRush 2025 | Robotics Club, MNNIT |
| **Pupil** · peak rating 1398 | [Codeforces](https://codeforces.com/profile/absolutabhay) | Competitive programming |

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-analytics-dark.svg" />
  <img width="100%" alt="06 · GitHub Analytics" src="assets/h-analytics-light.svg" />
</picture>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://github-stats-extended.vercel.app/api?username=Abhay030405&show_icons=true&include_all_commits=true&card_width=440&border_radius=10&custom_title=GitHub%20Activity&bg_color=0d1117&title_color=8aa4ff&text_color=c9d1d9&icon_color=8aa4ff&ring_color=8aa4ff&border_color=30363d" />
    <img width="49%" alt="GitHub stats for Abhay030405" src="https://github-stats-extended.vercel.app/api?username=Abhay030405&show_icons=true&include_all_commits=true&card_width=440&border_radius=10&custom_title=GitHub%20Activity&bg_color=ffffff&title_color=3b5bdb&text_color=1f2328&icon_color=3b5bdb&ring_color=3b5bdb&border_color=d0d7de" />
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://github-stats-extended.vercel.app/api/top-langs?username=Abhay030405&layout=compact&langs_count=6&hide=jupyter%20notebook%2Chtml%2Ccss%2Cmdx%2Cplpgsql&card_width=440&border_radius=10&custom_title=Most%20Used%20Languages&bg_color=0d1117&title_color=8aa4ff&text_color=c9d1d9&icon_color=8aa4ff&ring_color=8aa4ff&border_color=30363d" />
    <img width="49%" alt="Most used languages" src="https://github-stats-extended.vercel.app/api/top-langs?username=Abhay030405&layout=compact&langs_count=6&hide=jupyter%20notebook%2Chtml%2Ccss%2Cmdx%2Cplpgsql&card_width=440&border_radius=10&custom_title=Most%20Used%20Languages&bg_color=ffffff&title_color=3b5bdb&text_color=1f2328&icon_color=3b5bdb&ring_color=3b5bdb&border_color=d0d7de" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://streak-stats.demolab.com?user=Abhay030405&card_width=880&border_radius=10&date_format=M%20j%5B%2C%20Y%5D&background=0d1117&border=30363d&stroke=30363d&ring=8aa4ff&fire=8aa4ff&currStreakNum=e6edf3&sideNums=e6edf3&currStreakLabel=8aa4ff&sideLabels=c9d1d9&dates=8b949e" />
    <img width="99%" alt="Contribution streak for Abhay030405" src="https://streak-stats.demolab.com?user=Abhay030405&card_width=880&border_radius=10&date_format=M%20j%5B%2C%20Y%5D&background=ffffff&border=d0d7de&stroke=d0d7de&ring=3b5bdb&fire=3b5bdb&currStreakNum=1f2328&sideNums=1f2328&currStreakLabel=3b5bdb&sideLabels=1f2328&dates=57606a" />
  </picture>
</p>

<!--
  Contribution snake: generated by .github/workflows/profile-assets.yml.
  Uncomment once that workflow has run successfully (GitHub Actions must be enabled on the account).
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/snake-dark.svg" />
    <img width="100%" alt="Contribution graph animated as a snake" src="assets/snake-light.svg" />
  </picture>
</p>
-->

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/h-contact-dark.svg" />
  <img width="100%" alt="07 · Contact" src="assets/h-contact-light.svg" />
</picture>

<p align="center">Open to conversations about agentic AI, LLM evaluation and backend systems, and to internship and engineering roles.</p>

<p align="center">
  <a href="https://abhay.si"><img height="40" alt="Portfolio: abhay.si" src="assets/btn-portfolio.svg" /></a>&nbsp;
  <a href="https://www.linkedin.com/in/abhay-agarwal-mnnit"><img height="40" alt="LinkedIn" src="assets/btn-linkedin.svg" /></a>&nbsp;
  <a href="https://github.com/Abhay030405"><img height="40" alt="GitHub" src="assets/btn-github.svg" /></a>&nbsp;
  <a href="mailto:itsabhay@abhay.si"><img height="40" alt="Email: itsabhay@abhay.si" src="assets/btn-email.svg" /></a>
</p>

<br />

<p align="center">
  <img width="100%" alt="Thanks for stopping by. itsabhay@abhay.si · abhay.si · github.com/Abhay030405" src="assets/footer.svg" />
</p>
