This page is about the example of encoder usage

.. contents:: 
    :local: 
    :depth: 2

	
1.Brief
========	


	
2.How to update
===============

Step 1: Update comment usging Doxygen format
--------------------------------------------



Step 2: Generate xml files by Doxygen
--------------------------------------
  

 
Step 2: use

::

  ddd
 
Step 3: use

::

  ddd
 
Step 4: use

::

  ddd
 
Step 5: use

::

  ddd
 

	
3.Doxygen documentation format
============================

   - ///> : for single line comment.
   - /** my comments */ : for multi-line comments.
   - @page: new page in html page.Currently, tool can add more than one pages under single wiki page.	  
   - @brief: brief inroduction for class,structure , function or pages etc.
   - @param: function parameters description.
   - @return: return value description.
   - @code ... @endcode: for example code.
 
  For more doxgen documentation format, please refer to []()
  
  For Doxygen configration,please refer to []()
 
	
4.Configuration files for python script
=====================================
 Configuration files are used to designed the layout of wiki page.
 Current configuration files for python script are listed as below:
 
  - Home.rest        for wiki home page
  - ISVEncoder.rest  for class ISVCEncoder wiki page
  - ISVDecoder.rest  for class ISVCDecoder wiki page
  - UsageExampleFoEnecoder.rest  for encoder example usage wiki page
  - UsageExampleForDecoder.rest  for decoder example usage wiki page
  - Note: each .rest configuration file maps to single wiki page. 
  
  You can add class, structure and page in any position of wiki pages.

4.1 Add/change page
--------------------
  For those pages with comment format "@page" in API files, you can add those pages
in any position with below command in .rest configure files.

    - "your description for this page"
	- <DoxyGen2RST page=PageName>

  For example,you can refer to [EncoderUsageExample2]()

4.2 Add/change class
--------------------
  You can add any class in the API file if you want using below format in the .rest file.
    - "your description for this class"
	- <DoxyGen2RST class=ClassName>
  If you want to remove the class from the wiki page,just remove it from the .rest file.	
  For example,you can refer to [ISVCEncoder]()  

4.3 Add/change structure
------------------------
 You can add any class in the API file if you want using below format in the .rest file.
    - "your description for this structure"
	- <DoxyGen2RST class=StructureName>
  If you want to remove the class from the wiki page,just remove it from the .rest file.
  It is the same with class.
 
4.4 Add new  structure
------------------------
   As each .rest configuration file maps to single wiki page, new .rest file is needed if you want 
   to add new wiki page.You can use one of the existing .rest file as template.For how to place class,
   structure, page etc.,please refer to 4.1~4.3.You need to add link in the home.rest for you new wiki 
   page if you want by using below format in the home.rest:
     - `YourWikiPage <wiki/YourWikiPageName>`_
   
   You can refer to  for example. 

5.Tool Requirement
========================
  In order to transform API comments into wiki page,tow tools are needed,Doxygen and phython.
Doxygen
-------
  Doxygen is used to generate intermediate xml files which used in python script in next step.
  Please go to doxugen official website [Doxygen](http://www.stack.nl/~dimitri/Doxygen/) , and choose correct package
  based on you OS.
python
-------
  Python script of this tool is used to transform the intermediate xml files into wiki format page.Please go to python official website [Python](https://www.python.org/) and choose correct package bases on your OS.The default version of this tools is python 2.7.

  In addition, lxml library is needed to parse xml files.You can run below command line to install lxml library.

    - For Mac OS or Windows： easy_install lxml

 And you can refer to [lxml installation](http://lxml.de/installation.html)
 
 
  



