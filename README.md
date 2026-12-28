# Rewriting RTL: what LLMs add beyond the tool

**Can an AI model make working FPGA designs smaller, faster and lower in power than Vivado can on its own?**

![Animation: the three-role workflow, three versions of a 16-bit multiplier, and the average improvements](assets/overview.gif)

FPGA tools such as Vivado optimize a circuit, but they must keep its cycle-by-cycle behavior. Bigger gains often need the code itself to be rewritten. We tested whether large language models (LLMs) can do that safely, using 14 designs and two models.

🏆 This work won **second place** in the ICCD 2025 LLMs for Hardware Design Challenge.

> [!NOTE]
> This repository holds the prompts, results and figures from our manuscript for *IEEE Design & Test*, which isn't published yet. The RTL designs, testbenches and Vivado reports aren't included.

## Main findings

- ✅ **GPT-5.6** produced working code for **all 14 designs**. Compared with Vivado's own optimization, it used 24.5% fewer LUTs, 26.5% fewer flip-flops, 8.4% less power and had 7.2% less delay on average.
- ⚠️ **Qwen3.8-27B** gave larger savings, but only on the **8 designs it completed**. It failed on all four industrial designs.
- 🔧 **Vivado's performance settings alone** didn't help on average. They used 8.1% more LUTs and 3.7% more power than the default settings.

## How it works

Three separate AI roles work on each design. Every rewrite must pass functional checks before it is measured.

| Role | Job |
|---|---|
| 🔍 **Analyzer** | Reads the code and Vivado reports, then lists problems that a code change can fix |
| 🛠️ **Solver** | Rewrites the code, keeping the same interface |
| 🧐 **Reviewer** | Compares the measured results and improves the code, or leaves it unchanged |

If a check fails, the model gets the error message and up to three tries to fix it. See the **[full prompts](prompts)**.

<details>
<summary>Detailed workflow diagram</summary>

![Workflow with the analyzer, solver and reviewer, the Vivado checks and the error-fix loops](assets/workflow.png)

</details>

### Checks on every design

1. **Behavioral simulation** with the design's own testbench
2. **Random comparison** of the original and rewritten code, using the same inputs
3. **Post-implementation simulation** of the final routed circuit

## Results

![Bar chart of average improvement over default Vivado for power, LUTs, flip-flops and delay](assets/average_improvement.png)

*Average improvement over default Vivado. Higher is better. CDP is core dynamic power. Qwen3.8-27B is averaged over the 8 designs it completed.*

### Compared with Vivado's own optimization

| Average reduction | GPT-5.6 (14 designs) | Qwen3.8-27B (8 designs) |
|---|---:|---:|
| Core dynamic power | 8.43% | 16.60% |
| LUTs | 24.48% | 32.71% |
| Flip-flops | 26.49% | 65.33% |
| Critical path delay | 7.22% | 5.66% |
| **Designs that passed** | **14 of 14** | **8 of 14** |

The Qwen3.8-27B averages leave out the largest and hardest designs, so the two columns aren't a direct comparison.

### Example: a 16-bit multiplier

| Version | LUTs | Flip-flops | Power (mW) | Delay (ns) | Cycles |
|---|---:|---:|---:|---:|---:|
| Original, default Vivado | 93 | 70 | 0.622 | 3.299 | 17 |
| GPT-5.6 | 67 | 54 | 1.267 | 3.654 | 17 |
| Qwen3.8-27B | 18 | 35 | 0.709 | 3.774 | 2 |

GPT-5.6 kept the same method but replaced a large shifter with a simple shift register. Qwen3.8-27B replaced the whole method with one multiplication. Its result is correct but arrives after 2 cycles instead of 17, so it works only where that change in timing is allowed.

Both versions are smaller, but both also use more power than the original. This is why every rewrite needs to be measured.

<details>
<summary>Results for all 14 designs</summary>

Each cell shows **power (mW) / LUTs / flip-flops / delay (ns)**.

| Design | Vivado default | Vivado optimized | GPT-5.6 | Qwen3.8-27B |
|---|---|---|---|---|
| **ICCD** | | | | |
| `accu` | 0.690 / 13 / 13 / 0.797 | 0.770 / 14 / 13 / 0.852 | 0.653 / 13 / 13 / 1.426 | 0.648 / 13 / 13 / 1.426 |
| `comparator4` | 0.437 / 5 / 3 / 2.371 | 0.437 / 5 / 3 / 2.371 | 0.418 / 5 / 3 / 2.124 | 0.418 / 5 / 3 / 2.124 |
| `seqdec` | 0.459 / 5 / 5 / 3.000 | 0.448 / 6 / 5 / 2.466 | 0.372 / 2 / 3 / 1.029 | 0.331 / 4 / 5 / 1.097 |
| **RTLLM** | | | | |
| `adder16` | 0.739 / 16 / 0 / 5.701 | 0.733 / 16 / 0 / 5.697 | 0.644 / 16 / 0 / 4.861 | 0.644 / 16 / 0 / 4.861 |
| `div16` | 11.798 / 762 / 0 / 20.607 | 10.757 / 755 / 0 / 20.690 | 10.866 / 422 / 0 / 16.576 | Failed |
| `radix2div` | 0.482 / 60 / 33 / 5.662 | 0.419 / 64 / 33 / 5.629 | 0.435 / 67 / 32 / 5.247 | Failed |
| `multi16` | 0.622 / 93 / 70 / 3.299 | 0.780 / 97 / 70 / 4.041 | 1.267 / 67 / 54 / 3.654 | 0.709 / 18 / 35 / 3.774 |
| `LIFO` | 0.542 / 16 / 25 / 2.814 | 0.518 / 20 / 25 / 2.246 | 0.477 / 11 / 8 / 2.674 | 0.483 / 11 / 7 / 3.069 |
| `multbooth8` | 0.942 / 73 / 86 / 3.441 | 1.198 / 74 / 86 / 3.412 | 0.933 / 62 / 70 / 4.002 | 1.578 / 0 / 1 / 3.194 |
| `multpipe8` | 1.011 / 74 / 92 / 2.948 | 1.107 / 86 / 92 / 3.146 | 0.671 / 43 / 45 / 2.772 | 0.444 / 85 / 34 / 2.904 |
| **Industrial** | | | | |
| `ibex_alu` | 47.516 / 258 / 0 / 7.960 | 49.278 / 255 / 0 / 7.913 | 47.516 / 258 / 0 / 7.960 | Failed |
| `ibex_multdiv_fast` | 2.083 / 468 / 75 / 1.692 | 2.276 / 542 / 81 / 2.132 | 1.606 / 453 / 48 / 2.051 | Failed |
| `ibex_regfile` | 5.562 / 607 / 992 / 1.203 | 5.562 / 607 / 992 / 1.203 | 5.562 / 607 / 992 / 1.203 | Failed |
| `axil2apb` | 1.100 / 83 / 214 / 1.233 | 1.125 / 103 / 214 / 1.512 | 1.100 / 83 / 214 / 1.233 | Failed |

</details>

The data is also available as a **[CSV file](results/table_ii_ppa.csv)**. To recalculate the averages:

```bash
python results/averages.py
```

## Test setup

| | |
|---|---|
| FPGA | AMD Alveo U200 (`xcu200-fsgd2104-2-e`) |
| Tool | AMD Vivado 2025.2 |
| Clock | 50 or 100 MHz |
| Models | GPT-5.6 through its web interface, and Qwen3.8-27B run locally with Ollama (4-bit) |
| Runs | Three independent runs per design and model |

| Designs | Count | Source |
|---|---:|---|
| ICCD | 3 | [ICCD 2025 LLMs for Hardware Design Challenge](https://www.iccd-conf.com/llm_competition.html) |
| RTLLM | 7 | RTLLM benchmark (Lu et al., ASP-DAC 2024) |
| Industrial | 4 | Three modules from the [lowRISC Ibex core](https://github.com/lowRISC/ibex) and an AXI4-Lite-to-APB bridge |

## Limits

- Some rewrites made delay or power worse.
- The checks use simulation, not a formal proof that the circuits are equivalent.
- The review step runs once, instead of repeating until the results stop improving.

## Authors

**Fariza Siddiqua** and **Md Maruf Hossain Shuvo**

Department of Electrical and Computer Engineering, The University of Texas at El Paso
