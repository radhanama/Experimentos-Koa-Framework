# Gera main.pdf com pdflatex + bibtex (via latexmk)
all: main.pdf

main.pdf: main.tex referencias.bib secoes/*.tex figuras/*.tex thesispuc.cls abnt-alf.bst
	latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	latexmk -C main.tex

.PHONY: all clean
