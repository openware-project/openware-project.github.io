CHROME ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
HEADLESS = "$(CHROME)" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
	--user-data-dir=$(CURDIR)/build/chrome
PAGE ?= index.html
DIAGRAMS = $(patsubst diagrams/%.dot,img/%.svg,$(wildcard diagrams/*.dot)) \
	$(patsubst diagrams/%.py,img/%.svg,$(wildcard diagrams/*.py))

.PHONY: help serve shots diagrams clean

help:
	@echo "make serve      the site on http://localhost:8000"
	@echo "make diagrams   img/*.svg from diagrams/*.py (illustration kit) and *.dot (Graphviz)"
	@echo "make shots      build/desktop.png (1440 px) and build/phone.png (390 px) of PAGE (index.html)"
	@echo "make clean      remove build/"

serve:
	python3 -m http.server 8000

diagrams: $(DIAGRAMS)

# Drawn with the illustration skill's kit (~/.claude/skills/illustration); previews and lint in build/diagrams/.
img/%.svg: diagrams/%.py
	python3 $<

# Graphviz measures the text in Menlo; the browser falls back to another monospace of the same width.
img/%.svg: diagrams/%.dot
	dot -Tsvg $< | sed 's/font-family="Menlo"/font-family="Menlo, Consolas, DejaVu Sans Mono, monospace"/g' > $@

shots:
	mkdir -p build
	$(HEADLESS) --window-size=1440,14000 --screenshot=$(CURDIR)/build/desktop.png file://$(CURDIR)/$(PAGE)
	$(HEADLESS) --window-size=800,24000 --screenshot=$(CURDIR)/build/phone-frame.png "file://$(CURDIR)/tools/phone.html?$(PAGE)"
	python3 -c "from PIL import Image; Image.open('build/phone-frame.png').crop((0, 0, 390, 24000)).save('build/phone.png')"
	rm build/phone-frame.png

clean:
	rm -rf build
