.. contents:: 
    :local: 
    :depth: 2


1. yy
2. 444




   - doxygen
	ddd
    - `ISVCDecoder <wiki/ISVCDecoder>`_
    - `Example code for encoder usage <wiki/UsageExampleForEncoder>`_
    - `Example code for decoder usage <wiki/UsageExampleForDecoder>`_
  

	
Doxygen documentation format
============================
``

  '//declare a decoder'
  'ISVCDecoder *pSvcDecoder;'
dddd
  '//input: encoded bitstream start position; should include start code prefix
  unsigned char *pBuf =...;
  //input: encoded bitsteam length; should include the size of start code prefix
  int iSize =...;
  //output: [0~2] for Y,U,V buffer
  unsigned char *pData[3] =...;
  //in-out: declare the output buffer info
  SBufferInfo sDstBufInfo;
  memset(&sDstBufInfo, 0, sizeof(SBufferInfo));`

Step 2:create a decoder

::


dddddd

	
Tool Requirement
========================
  In order to transform API comments into wiki page,tow tools are needed,doxygen and phython.
doxygen
-------
  doxygen is used to generate intermediate xml files which used in python script in next step.
  Please go to doxugen official website [doxygen](http://www.stack.nl/~dimitri/doxygen/) , and choose correct package
  based on you OS.
python
-------
  Python script of this tool is used to transform the intermediate xml files into wiki format page.Please go to python official website [Python](https://www.python.org/) and choose correct package bases on your OS.The default version of this tools is python 2.7.

  In addition, lxml library is needed to parse xml files.You can run below command line to install lxml library.

    - For Mac OS or Windows： easy_install lxml

 And you can refer to [lxml installation](http://lxml.de/installation.html)