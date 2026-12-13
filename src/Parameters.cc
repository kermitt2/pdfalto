#include "Parameters.h"
#include <cstdlib>

#if MULTITHREADED
#  define lockGlobalParams            gLockMutex(&mutex)
#  define unlockGlobalParams          gUnlockMutex(&mutex)
#else
#  define lockGlobalParams
#  define unlockGlobalParams
#endif

Parameters *parameters = NULL;

Parameters::Parameters() {
  vectorCoordsOnly = gFalse;
  vectorPathLimit = 0;
  vectorBoxes = gFalse;
  discardClippedText = gFalse;
  noBitmapImage = gFalse;
}

Parameters::~Parameters() {}

void Parameters::setFilesCountLimit(int count) {
	lockGlobalParams;
	filesCountLimit = count;
	unlockGlobalParams;
}

void Parameters::setDisplayImage(GBool image) {
  lockGlobalParams;
  displayImage = image;
  unlockGlobalParams;
}

void Parameters::setNoBitmapImage(GBool noBitmapImageAttr) {
  lockGlobalParams;
  noBitmapImage = noBitmapImageAttr;
  unlockGlobalParams;
}

void Parameters::setDisplayText(GBool text) {
  lockGlobalParams;
  displayText = text;
  unlockGlobalParams;
}

/*void Parameters::setDisplayBlocks(GBool block) {
  lockGlobalParams;
  displayBlocks = block;
  unlockGlobalParams;
}*/

void Parameters::setDisplayOutline(GBool outl) {
  lockGlobalParams;
  displayOutline = outl;
  unlockGlobalParams;
}

void Parameters::setCutAllPages(GBool cutPages) {
  lockGlobalParams;
  cutAllPages = cutPages;
  unlockGlobalParams;
}

void Parameters::setFullFontName(GBool fullFontsNames) {
  lockGlobalParams;
  fullFontName = fullFontsNames;
  unlockGlobalParams;
}

/*void Parameters::setImageInline(GBool imagesInline) {
  lockGlobalParams;
  imageInline = imagesInline;
  unlockGlobalParams;
}*/

// PL
void Parameters::setReadingOrder(GBool readingOrders) {
  lockGlobalParams;
  readingOrder = readingOrders;
  unlockGlobalParams;
}

void Parameters::setDiscardClippedText(GBool discardClippedTextA) {
  lockGlobalParams;
  discardClippedText = discardClippedTextA;
  unlockGlobalParams;
}

void Parameters::setCharReadingOrderAttr(GBool charReadingOrderAttrs) {
  lockGlobalParams;
  charReadingOrderAttr = charReadingOrderAttrs;
  unlockGlobalParams;
}

void Parameters::setOcr(GBool ocrA) {
	lockGlobalParams;
	ocr = ocrA;
	unlockGlobalParams;
}

void Parameters::setNoLineNumbers(GBool noLineNumberAttrs) {
  lockGlobalParams;
  noLineNumbers = noLineNumberAttrs;
  unlockGlobalParams;
}

void Parameters::setSkipGraphs(GBool skipGraphsAttr) {
  lockGlobalParams;
  skipGraphs = skipGraphsAttr;
  unlockGlobalParams;
}

void Parameters::setVectorCoordsOnly(GBool vectorCoordsOnlyAttr) {
  lockGlobalParams;
  vectorCoordsOnly = vectorCoordsOnlyAttr;
  unlockGlobalParams;
}

void Parameters::setVectorPathLimit(int limit) {
  lockGlobalParams;
  vectorPathLimit = limit;
  unlockGlobalParams;
}

void Parameters::setVectorBoxes(GBool vectorBoxesAttr) {
  lockGlobalParams;
  vectorBoxes = vectorBoxesAttr;
  unlockGlobalParams;
}

void Parameters::saveToXML(const char *fileName,int firstPage,int lastPage){
	char tmp[10];

  	xmlNodePtr confNode = NULL;
  	xmlNodePtr tool = NULL;
  	xmlNodePtr name = NULL;
  	xmlNodePtr version = NULL;
  	xmlNodePtr desc = NULL;
  	xmlNodePtr param = NULL;
  	xmlDocPtr confDoc =NULL;


	confDoc = xmlNewDoc((const xmlChar*)VERSION);
	confNode = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_CONF);
	tool = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_TOOL);
	name = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_NAME);
	version =  xmlNewNode(NULL,(const xmlChar*)TAG_PAR_VER);
	desc = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_DESC);
	
	xmlDocSetRootElement(confDoc,confNode);
	xmlAddChild(confNode,tool);
	xmlAddChild(tool,name);
	xmlAddChild(tool,version);
	xmlAddChild(tool,desc);
	
	param = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_PARAM);
	xmlNewProp(param,(const xmlChar*)"name",(const xmlChar*)"first page");
	xmlNewProp(param,(const xmlChar*)"form",(const xmlChar*)"-f");
	xmlNewProp(param,(const xmlChar*)"default",(const xmlChar*)"1");
	xmlNewProp(param,(const xmlChar*)"type",(const xmlChar*)"int");
	xmlNewProp(param,(const xmlChar*)"help",(const xmlChar*)"first page to convert");
	snprintf(tmp, sizeof(tmp), "%d", firstPage);
	xmlNodeSetContent(param,(const xmlChar*)tmp);
	xmlAddChild(confNode,param);

	param = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_PARAM);
	xmlNewProp(param,(const xmlChar*)"name",(const xmlChar*)"last page");
	xmlNewProp(param,(const xmlChar*)"form",(const xmlChar*)"-l");
	xmlNewProp(param,(const xmlChar*)"default",(const xmlChar*)"10000");
	xmlNewProp(param,(const xmlChar*)"type",(const xmlChar*)"int");
	xmlNewProp(param,(const xmlChar*)"help",(const xmlChar*)"last page to convert");
	if (lastPage == 0){lastPage=10000;}
	snprintf(tmp, sizeof(tmp), "%d", lastPage);
	xmlNodeSetContent(param,(const xmlChar*)tmp);
	xmlAddChild(confNode,param);

	param = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_PARAM);
	xmlNewProp(param,(const xmlChar*)"name",(const xmlChar*)"noText");
	xmlNewProp(param,(const xmlChar*)"form",(const xmlChar*)"-noText");
	xmlNewProp(param,(const xmlChar*)"default",(const xmlChar*)"False");
	xmlNewProp(param,(const xmlChar*)"help",(const xmlChar*)"do not extract text");
	if (!getDisplayText()){snprintf(tmp, sizeof(tmp), "True");}
	else {snprintf(tmp, sizeof(tmp), "False");}
	xmlNodeSetContent(param,(const xmlChar*)tmp);
	xmlAddChild(confNode,param);

	param = xmlNewNode(NULL,(const xmlChar*)TAG_PAR_PARAM);
	xmlNewProp(param,(const xmlChar*)"name",(const xmlChar*)"noImage");
	xmlNewProp(param,(const xmlChar*)"form",(const xmlChar*)"-noImage");
	xmlNewProp(param,(const xmlChar*)"default",(const xmlChar*)"False");
	xmlNewProp(param,(const xmlChar*)"help",(const xmlChar*)"do not extract images");
	if (!getDisplayImage()){snprintf(tmp, sizeof(tmp), "True");}
	else  {snprintf(tmp, sizeof(tmp), "False");}
	xmlNodeSetContent(param,(const xmlChar*)tmp);
	xmlAddChild(confNode,param);

//	getDisplayText() 
//	GBool getDisplayBlocks() 
//	GBool getDisplayImage() 
//	GBool getDisplayOutline() 
//	GBool getCutAllPages() 
//	GBool getFullFontName() 
//	GBool getImageInline() 
	
	xmlSaveFile(fileName,confDoc);
  	xmlFreeDoc(confDoc);
}
