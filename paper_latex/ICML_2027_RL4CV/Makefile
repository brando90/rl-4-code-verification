REPO_ROOT := ../..
EXP26_DIR := $(REPO_ROOT)/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013
EXP27_DIR := $(REPO_ROOT)/experiments/27_tech_report_draft
PYTHON    ?= python3
PDFLATEX  := pdflatex -interaction=nonstopmode -halt-on-error

E34_DATA := $(REPO_ROOT)/experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results/e34_summary.json
E39_DATA := $(REPO_ROOT)/experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results/e39_results.json
E26_DATA := $(EXP26_DIR)/forecasts/e26_forecast.json $(EXP26_DIR)/results/e26_5cell_analysis_12-28-2026.json $(E34_DATA) $(E39_DATA) $(wildcard $(EXP26_DIR)/analysis/out/results_e26.json)
FIGS := figures/fig_rg_length_audit.pdf figures/fig_cross_family_sft.pdf figures/fig_exp25_collapse.pdf figures/fig_exp26_overview.pdf figures/fig_exp39_spec_coupling.pdf

.PHONY: all macros figures icml arxiv check clean

all: macros figures icml arxiv check

macros: generated/e26_numbers.tex

generated/e26_numbers.tex: $(EXP27_DIR)/scripts/fill_e26_numbers.py $(E26_DATA)
	$(PYTHON) $(EXP27_DIR)/scripts/fill_e26_numbers.py $(EXP26_DIR)
	mkdir -p generated
	cp $(EXP27_DIR)/generated/e26_numbers.tex generated/e26_numbers.tex

figures: $(FIGS)

$(FIGS): scripts/make_paper_figures.py $(E26_DATA)
	$(PYTHON) scripts/make_paper_figures.py $(REPO_ROOT)

icml: 00_main_icml2027.pdf

arxiv: 00_main_arxiv.pdf

00_main_icml2027.pdf: 00_main_icml2027.tex body.tex refs_anon.bib $(wildcard sections/*.tex) $(FIGS) generated/e26_numbers.tex
	$(PDFLATEX) 00_main_icml2027.tex
	bibtex 00_main_icml2027
	$(PDFLATEX) 00_main_icml2027.tex
	$(PDFLATEX) 00_main_icml2027.tex
	$(PDFLATEX) 00_main_icml2027.tex
	grep -iE "Overfull|Undefined|Warning:" 00_main_icml2027.log || true
	rm -f 00_main_icml2027.aux 00_main_icml2027.bbl 00_main_icml2027.blg 00_main_icml2027.log 00_main_icml2027.out

00_main_arxiv.pdf: 00_main_arxiv.tex body.tex refs_arxiv.bib $(wildcard sections/*.tex) $(FIGS) generated/e26_numbers.tex
	$(PDFLATEX) 00_main_arxiv.tex
	bibtex 00_main_arxiv
	$(PDFLATEX) 00_main_arxiv.tex
	$(PDFLATEX) 00_main_arxiv.tex
	$(PDFLATEX) 00_main_arxiv.tex
	grep -iE "Overfull|Undefined|Warning:" 00_main_arxiv.log || true
	rm -f 00_main_arxiv.aux 00_main_arxiv.bbl 00_main_arxiv.blg 00_main_arxiv.log 00_main_arxiv.out

check:
	$(PYTHON) scripts/check_sources.py $(REPO_ROOT)

clean:
	rm -f *.aux *.bbl *.blg *.log *.out *.fls *.fdb_latexmk *.synctex.gz
