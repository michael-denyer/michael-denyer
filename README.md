<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/profile-banner-night.svg?v=2">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/profile-banner-day.svg?v=2">
    <img src="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/profile-banner-day.svg?v=2" width="100%" alt="Michael Denyer, bioinformatics, scientific Python, Rust, C, AI, and repository stars">
  </picture>
</p>

<p align="center">
  I build bioinformatics and AI tools for the jobs that eat your afternoon: slow analyses, unfamiliar codebases, and agents that need the same explanation again. Mostly Python, Rust, and C, with occasional detours into <a href="https://michael-denyer.github.io/">cats</a> and <a href="https://michael-denyer.github.io/everything-must-go/">cosmic destruction</a>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-1f6f8b?style=flat&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Rust-17324d?style=flat&logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/C-526878?style=flat&logo=c&logoColor=white" alt="C">
  <img src="https://img.shields.io/badge/PySpark-f06a3c?style=flat&logo=apachespark&logoColor=white" alt="PySpark">
  <img src="https://img.shields.io/badge/Databricks-d94f32?style=flat&logo=databricks&logoColor=white" alt="Databricks">
  <img src="https://img.shields.io/badge/Docker-2d8fb0?style=flat&logo=docker&logoColor=white" alt="Docker">
</p>

<p align="center">
  <a href="#bioinformatics"><strong>Bioinformatics</strong></a> &nbsp;·&nbsp;
  <a href="#ai-development"><strong>AI development</strong></a> &nbsp;·&nbsp;
  <a href="#other-apps"><strong>Other apps</strong></a> &nbsp;·&nbsp;
  <a href="#open-source-contributions"><strong>Contributions</strong></a> &nbsp;·&nbsp;
  <a href="https://michael-denyer.github.io/"><strong>Website ↗</strong></a>
</p>

## Bioinformatics

<sub>Fast native engines and plots for GWAS, phasing, imputation, and fine-mapping.</sub>

<table width="100%">
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://github.com/michael-denyer/jamma"><img src="https://raw.githubusercontent.com/michael-denyer/jamma/master/logos/JAMMA_Large_Logo_v2.png" width="144" alt="JAMMA"></a>
    </td>
    <td valign="top">
      <h3><a href="https://github.com/michael-denyer/jamma">JAMMA</a></h3>
      <p>Get more GWAS done with the compute you have. JAMMA accelerates kinship and association testing with native C kernels, processes genotypes in chunks to control memory use, and reuses eigendecompositions across phenotypes. Keep familiar GEMMA commands or use the Python API.</p>
      <p><a href="https://pypi.org/project/jamma/">PyPI</a> · <a href="https://github.com/michael-denyer/jamma#performance">Benchmarks</a> · <a href="https://github.com/michael-denyer/jamma-lean-proofs">Lean 4 proofs</a></p>
      <p><sub>C · Python · See also my <a href="https://github.com/michael-denyer/numpy-mkl">numpy-mkl fork</a> for 64-bit Intel MKL wheels</sub></p>
    </td>
  </tr>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://github.com/michael-denyer/fast-beagle-5.5"><img src="https://raw.githubusercontent.com/michael-denyer/fast-beagle-5.5/main/docs/logo.jpg" width="120" alt="Fast Beagle"></a>
    </td>
    <td valign="top">
      <h3><a href="https://github.com/michael-denyer/fast-beagle-5.5">Fast Beagle</a></h3>
      <p>Phase and impute larger cohorts with less waiting and less RAM. These C ports of Beagle 5.4 and 5.5 preserve each Java release's VCF output byte for byte at the same thread count, and add BGEN output. The 5.5 benchmarks show 1.5× to over 3× faster runs, with memory use reduced by up to 3.5×.</p>
      <p><a href="https://github.com/michael-denyer/fast-beagle-5.5">Beagle 5.5 edition</a> · <a href="https://github.com/michael-denyer/fast-beagle-5.4">Beagle 5.4 edition</a> · <a href="https://github.com/michael-denyer/fast-beagle-5.5/blob/main/docs/perf-baseline.md">Benchmarks</a></p>
      <p><sub>C · Byte-identical VCF output · Native BGEN support</sub></p>
    </td>
  </tr>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://github.com/michael-denyer/pySusie"><img src="images/pysusie-logo.svg" width="120" alt="pySusie"></a>
    </td>
    <td valign="top">
      <h3><a href="https://github.com/michael-denyer/pySusie">pySusie</a>&nbsp; <img src="images/badges/new.svg" width="56" height="20" align="middle" alt="New"></h3>
      <p>Narrow GWAS peaks down to candidate causal variants in Python. pySusie is a Rust port of susieR 2.0.0 with a Python API for individual-level and summary-statistic fine-mapping, returning posterior inclusion probabilities and credible sets. Its validation suite checks supported fits bit for bit against pinned R oracles on Linux and macOS.</p>
      <p><a href="https://pypi.org/project/pySusie-v2/">PyPI</a> · <a href="https://github.com/michael-denyer/pySusie/blob/main/docs/python-api.md">Python API</a> · <a href="https://github.com/michael-denyer/pySusie/blob/main/docs/validation.md">Validation</a></p>
      <p><sub>Rust · Python · susieR 2.0.0 bit-exact parity</sub></p>
    </td>
  </tr>
  <tr>
    <td width="180" align="center" valign="middle">
      <a href="https://github.com/michael-denyer/pyLocusZoom"><img src="https://raw.githubusercontent.com/michael-denyer/pyLocusZoom/main/logo.svg" width="124" alt="pyLocusZoom"></a>
    </td>
    <td valign="top">
      <h3><a href="https://github.com/michael-denyer/pyLocusZoom">pyLocusZoom</a></h3>
      <p>Give your GWAS hits some context. Turn result tables into publication-ready figures or interactive plots, with LD, genes, and fine-mapping evidence alongside the association signal. Works with Pandas or PySpark, with built-in dog and cat references and support for other species.</p>
      <p><a href="https://pypi.org/project/pylocuszoom/">PyPI</a> · <a href="https://github.com/michael-denyer/pyLocusZoom#gallery">Plot gallery</a></p>
      <p><sub>Python · Pandas &amp; PySpark · Dog, cat &amp; custom genomes</sub></p>
    </td>
  </tr>
</table>

<p align="center">
  <a href="https://github.com/michael-denyer/pyLocusZoom"><img src="images/manhattan_qq_sidebyside.png" width="96%" alt="Manhattan and QQ plots produced with pyLocusZoom"></a>
  <br>
  <sub>Manhattan and QQ plots produced with <a href="https://github.com/michael-denyer/pyLocusZoom">pyLocusZoom</a>.</sub>
</p>

## AI development

<sub>Workflows, formal verification, memory, and tooling for coding agents.</sub>

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <h3><img src="images/icons/pstack.svg" width="40" height="40" align="middle" alt="">&nbsp; <a href="https://github.com/michael-denyer/pstack-claude">pstack</a>&nbsp; <img src="images/badges/trending.svg" width="82" height="20" align="middle" alt="Trending"></h3>
      <p>Make your coding agent earn its "done". Pstack gives it workflows to reproduce bugs, challenge designs, review changes, and verify the result. My port of Lauren Tan's pstack brings that discipline across agent harnesses.</p>
      <p><sub>Claude Code · Codex · OpenCode · Gemini CLI · Antigravity · + more</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><img src="images/icons/formal-verify.svg" width="40" height="40" align="middle" alt="">&nbsp; <a href="https://github.com/michael-denyer/agent-formal-verify">agent-formal-verify</a></h3>
      <p>Catch the concurrency bugs your tests can't reproduce. Agent-formal-verify gives your coding agent TLA+ model checking for thread protocols and Lean 4 proofs for sequential invariants, with explicit tool setup. Counterexamples map back to source locations, and the models stay in CI.</p>
      <p><sub>TLA+ · TLC · Lean 4</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><img src="images/icons/memory-mcp.svg" width="40" height="40" align="middle" alt="">&nbsp; <a href="https://github.com/michael-denyer/memory-mcp">Memory MCP</a></h3>
      <p>Your assistant should remember why you made that decision. Memory MCP carries project knowledge between sessions, puts frequently used facts straight into Claude Code's context, and retrieves the rest by meaning.</p>
      <p><sub>Hot cache · Semantic search · Knowledge graph</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><img src="images/icons/language-servers.svg" width="40" height="40" align="middle" alt="">&nbsp; Language servers</h3>
      <p>Help Claude Code follow definitions and references across Terraform files and linked Markdown docs. Drop-in LSP plugins for HashiCorp's terraform-ls and Marksman.</p>
      <p><a href="https://github.com/michael-denyer/terraform-lsp">Terraform</a> · <a href="https://github.com/michael-denyer/markdown-lsp">Marksman</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><img src="images/icons/swift-agent.svg" width="40" height="40" align="middle" alt="">&nbsp; <a href="https://github.com/michael-denyer/swift-agent">Swift Agent</a></h3>
      <p>Give Claude Code a local helper. Run Swift 1.5, Swift Bonsai 2, or another compatible ukisai model on your Apple Silicon Mac through splash. Servers start on demand.</p>
      <p><sub>Apple Silicon · splash · ukisai</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><img src="images/icons/claude-output-styles.svg" width="40" height="40" align="middle" alt="">&nbsp; <a href="https://github.com/michael-denyer/claude-output-styles">Claude output styles</a></h3>
      <p>Claude has plenty to say. Custom output styles for Claude Code that change how it writes without touching how it codes: Signal puts answers first with sourced numbers, while Wabi-Sabi writes plain prose that leaves open questions open.</p>
      <p><a href="https://github.com/michael-denyer/claude-output-styles/blob/main/docs/signal.md">Signal</a> · <a href="https://github.com/michael-denyer/claude-output-styles/blob/main/docs/wabi-sabi.md">Wabi-Sabi</a></p>
    </td>
  </tr>
</table>

## Other apps

<sub>Code forensics, WebGL art, and a steampunk personal workshop.</sub>

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/michael-denyer/black-box-unlock">Black Box Unlock</a></h3>
      <p align="center"><a href="https://github.com/michael-denyer/black-box-unlock"><img src="https://raw.githubusercontent.com/michael-denyer/black-box-unlock/main/assets/logo.png" height="160" alt="Black Box Unlock"></a></p>
      <p>Investigate your codebase like a crime scene. Black Box Unlock combines change history, hidden coupling, ownership, and CI failures to help you choose what to review or refactor first. Use it from the CLI or give coding agents direct access through MCP.</p>
      <p><sub>CLI · MCP server · Git forensics</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/michael-denyer/everything-must-go">Everything Must Go</a></h3>
      <p align="center"><a href="https://michael-denyer.github.io/everything-must-go/"><img src="https://raw.githubusercontent.com/michael-denyer/everything-must-go/main/public/og.jpg" height="160" alt="A black hole consuming a procedurally generated cosmos"></a></p>
      <p>An interactive WebGL apocalypse. A spinning black hole consumes a procedural cosmos over twelve minutes, then a new universe takes its place. Stir the gas, feed the black hole, or just watch it all go.</p>
      <p><a href="https://michael-denyer.github.io/everything-must-go/">Feed the black hole ↗</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <h3><a href="https://michael-denyer.github.io/">The Aether Works</a></h3>
      <p>My personal site, disguised as a steampunk workshop — cats, animated machinery, and brass gauges fed by live GitHub activity.</p>
      <p><a href="https://michael-denyer.github.io/">Step inside ↗</a> · <a href="https://github.com/michael-denyer/michael-denyer.github.io">Source</a></p>
    </td>
  </tr>
</table>

## Open-source contributions

| Project | Contributions | Links |
| :--- | :--- | :--- |
| **[colibri](https://github.com/JustVugg/colibri)** | Helping a tiny C inference engine run better on ARM, with kernel, profiling, portability, and memory-management fixes. | [PRs](https://github.com/JustVugg/colibri/pulls?q=is%3Apr+author%3Amichael-denyer) |
| **[code-review-graph](https://github.com/tirth8205/code-review-graph)** | Teaching a code knowledge graph to read R and notebooks, and fixing how it tracks calls at module scope. | [PRs](https://github.com/tirth8205/code-review-graph/pulls?q=is%3Apr+author%3Amichael-denyer) |
| **[qqman](https://github.com/satchellhong/qqman)** | Modernised the Python package for Python 3.10+. | [PR&nbsp;#3](https://github.com/satchellhong/qqman/pull/3) |

---

<div align="center">
  <h3>Meanwhile, at the Commit Café...</h3>
  <p><sub>Repositories become cats, recent commits become yarn, open pull requests wait at the door, and the contribution streak fills the food bowl.</sub></p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/cafe-night.svg?v=13">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/cafe-day.svg?v=13">
    <img src="https://raw.githubusercontent.com/michael-denyer/michael-denyer/output/cafe-day.svg?v=13" width="100%" alt="The Commit Café: animated cats represent repository activity, a dog represents open pull requests, and a bowl represents the contribution streak">
  </picture>
</div>
