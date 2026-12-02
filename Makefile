CHROME ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
HEADLESS = "$(CHROME)" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
	--user-data-dir=$(CURDIR)/build/chrome

.PHONY: help serve shots clean

help:
	@echo "make serve   the site on http://localhost:8000"
	@echo "make shots   build/desktop.png (1440 px) and build/phone.png (390 px) of index.html"
	@echo "make clean   remove build/"

serve:
	python3 -m http.server 8000

shots:
	mkdir -p build
	$(HEADLESS) --window-size=1440,2600 --screenshot=$(CURDIR)/build/desktop.png file://$(CURDIR)/index.html
	$(HEADLESS) --window-size=800,3400 --screenshot=$(CURDIR)/build/phone-frame.png file://$(CURDIR)/tools/phone.html
	python3 -c "from PIL import Image; Image.open('build/phone-frame.png').crop((0, 0, 390, 3400)).save('build/phone.png')"
	rm build/phone-frame.png

clean:
	rm -rf build
