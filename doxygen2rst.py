from __future__ import print_function
import re, sys, os, time, glob, errno, tempfile, binascii, subprocess, shutil
from lxml import etree
from optparse import OptionParser
import textwrap

VERSION = '0.1'
__all__ = ['DoxyGen2RST']
LINE_BREAKER = "\n"
MAX_COLUMN = 80 

def is_valid_uuid(uuid_string):
    uuid4hex = re.compile('[0-9a-f]{32}\Z', re.I)
    return uuid4hex.match(uuid_string) != None

def get_page(refid):
    fields = refid.split("_")
    if(is_valid_uuid(fields[-1][-32:])):
        return ["_".join(fields[0:-1]), fields[-1]]
    return [refid, None]

def mkdir_p(path):
    try:
        os.makedirs(path)
    except OSError as exc: # Python >2.5
        if exc.errno == errno.EEXIST and os.path.isdir(path):
            pass
        else: 
            raise
        
def _glob(path, *exts):
    path = os.path.join(path, "*") if os.path.isdir(path) else path + "*"
    return [f for files in [glob.glob(path + ext) for ext in exts] for f in files]

class DoxyGen2RST(object):
    """
    Customize the Doxygen XML output into RST format, then it can 
    be translated into all formats with the unified user interface.
    The Doxygen output itself is too verbose and not hard to be 
    organized for a good documentation.
    """
    
    def __init__(self, src, dst, missing_filename = "missing.rst", is_github = False):
        self.doxy_output_dir = os.path.join(src, "_doxygen", "xml")
        self.output_dir = dst
        self.rst_dir = src
        mkdir_p(dst)
        if(is_github):
            self.page_ext = ""
            self.anchor_prefix = "wiki-"
        else:
            self.anchor_prefix = ""
            self.page_ext = ".html"
        self.filter = ["*.rst", "*.rest"]
        self.re_doxy = "\s*<DoxyGen2RST\s(\S*)=(\S*)>"
        self.re_uml_begin = "\s*<plantUML\stype=(\S*)\sname=(\S*)\sbegin>"
        self.re_uml_end = "\s*<plantUML\send>"
        self.index_root = etree.parse(os.path.join(self.doxy_output_dir, "index.xml")).getroot()
        self.references = {}
        self.missed_types_structs = {}
        self.name_refid_map = {}
        self.build_references()
        self.page_references = {}
        self.missing_filename = missing_filename
        self.temp_uml_path = os.path.join(tempfile.gettempdir(), "uml_" + binascii.b2a_hex(os.urandom(15)))
        if os.path.exists(self.temp_uml_path):
            shutil.rmtree(self.temp_uml_path)
        os.mkdir(self.temp_uml_path)
        
    def _find_ref_id(self, kind, name):
        #print("_find_ref_id, %s - %s" %(kind, name))
        for comp in self.index_root.iter("compound"):
            if(comp.attrib["kind"].lower() == kind.lower() and 
               comp.findtext("name").lower() == name.lower()):
               return comp.attrib["refid"]
        return None
        
    def build_references(self):
        for file in _glob(self.rst_dir, *self.filter):
            filename = os.path.basename(file)
            fin = open(file,'r')  
            for line in fin.readlines():
                m = re.search(self.re_doxy, line)
                if(m):
                    ref_id = self._find_ref_id(m.groups()[0], m.groups()[1])
                    page_name = os.path.splitext(filename)[0]
                    self.references[ref_id] = [m.groups()[0], m.groups()[1], page_name, filename]
                    self.name_refid_map[m.groups()[1]] = ref_id
            fin.close()
        #print(self.references)
    
    def build_uml(self, filename, umlname):
        return ".. image:: images/" + umlname + ".png\r\n"
    
    def call_plantuml(self):
        java_bin = os.path.join(os.environ['JAVA_HOME'], "bin", "java")
        output_path = os.path.abspath(os.path.join(self.output_dir, "images"))
        cmds = ["\"" + java_bin + "\"", "-jar", "plantuml.jar", self.temp_uml_path + "/", "-o", output_path]
        print(" ".join(cmds))
        os.system(" ".join(cmds))
        shutil.rmtree(self.temp_uml_path)
    
    def generate(self):
        for file in _glob(self.rst_dir, *self.filter):
            filename = os.path.basename(file)
            fin = open(file,'r')  
            fout = open(os.path.join(self.output_dir, filename), 'w+')
            fuml = None
            uml_name = None
            uml_path = None
            for line in fin.readlines():
                m = re.search(self.re_uml_end, line)
                if(m):
                    fuml.write("@enduml\r\n")
                    fuml.close()
                    fuml = None
                    fout.write(self.build_uml(uml_path, uml_name))
                    uml_name = None
                    continue
                    
                m = re.search(self.re_uml_begin, line)
                if(m):
                    uml_name = m.groups()[1]
                    uml_path = os.path.join(self.temp_uml_path, uml_name + ".txt")
                    fuml = open(uml_path, "w+")
                    fuml.write("@startuml\r\n")
                elif(uml_name != None):
                    fuml.write(line)
                else:        
                    m = re.search(self.re_doxy, line)
                    if(m):
                        fout.write(self.covert_doxy(m.groups()[0], m.groups()[1]))
                    else:    
                        fout.write(line)
            fout.write(self._build_page_ref_notes())
            fin.close()
            fout.close()
            #print("%s --- %s" %( file, os.path.join(self.output_dir, filename)))
        self._build_missed_types_and_structs()
        self.call_plantuml()
        
    def make_para_title(self, title,  indent = 4):
        retstr = LINE_BREAKER
        if(title):
            retstr += "".ljust(indent, " ") + "| **" + title + "**" +  LINE_BREAKER
        return retstr
    
    def _build_title(self, title, flag = '=', ref = None):
        retstr = LINE_BREAKER
        if(ref):
            retstr += ".. _ref-" + ref + ":" + LINE_BREAKER + LINE_BREAKER
        retstr += title + LINE_BREAKER
        retstr += "".ljust(20, flag) + LINE_BREAKER
        retstr += LINE_BREAKER
        return retstr
    
    def _build_ref(self, node):
        text = node.text.strip()
        retstr = ""
        target = '`' + text + '`'
        retstr += target + "_ "
        if target in self.page_references:
            reflink = self.page_references[target]
            print("Link already added: %s == %s" % (reflink[0], node.attrib["refid"]))
            assert(reflink[0] == node.attrib["refid"])
            pass
        else:
            self.page_references[target] = (node.attrib["refid"], node.attrib["kindref"], text)
        
        return retstr
    
    def _build_code_block(self, node):
        retstr = "::" + LINE_BREAKER + LINE_BREAKER
        for codeline in node.iter("codeline"):
            retstr += "  "
            for phrases in codeline.iter("highlight"):
                if(phrases.text):
                    retstr += phrases.text.strip()
                for child in phrases:
                    if(child.text):
                        retstr += child.text.strip()
                    if(child.tag == "sp"):
                        retstr += " "
                    if(child.tag == "ref" and child.text):
                        #escape the reference in the code block
                        retstr += "" # self._build_ref(child)
                    if(child.tail):
                        retstr += child.tail.strip()
            retstr += LINE_BREAKER            
        return retstr
    
    def _build_itemlist(self, node):
        retstr = ""
        for para in node:
            if(para.tag != "para"):
                continue
            if(para.text):
                retstr += para.text.strip()
            for child in para:
                if(child.tag == "ref" and child.text):
                    retstr += self._build_ref(child)
                if(child.tail):
                    retstr += child.tail.strip()
                
        return retstr
    
    def _build_itemizedlist(self, node):
        retstr = LINE_BREAKER
        if(node == None):
            return ""
        for item in node:
            if(item.tag != "listitem"):
                continue
            retstr += "    - " + self._build_itemlist(item)
            retstr += LINE_BREAKER
        return retstr
    
    def _build_verbatim(self, node):
        retstr = LINE_BREAKER
        if(node.text):
            lines = node.text.splitlines()
            print(lines[0])
            m = re.search("{plantuml}\s(\S*)", lines[0]) 
            if(m):
                uml_name = "uml_" + m.groups()[0]
                uml_path = os.path.join(self.temp_uml_path, uml_name + ".txt")
                fuml = open(uml_path, "w+")
                fuml.write("@startuml\r\n")
                fuml.write("\n".join(lines[1:]))
                fuml.write("\r\n@enduml\r\n")
                retstr += self.build_uml(uml_path, uml_name)
            else:
                raise("ddd")
                retstr += "::" + LINE_BREAKER + LINE_BREAKER
                retstr += node.text

        return retstr
    
    def get_text(self, node):
        retstr = ""
        if(node == None):
            return ""
        for para in node:
            if(para.tag != "para"):
                continue
                
            no_new_line = False    
            if(para.text):
                retstr += textwrap.fill(para.text.strip(), MAX_COLUMN) + LINE_BREAKER + LINE_BREAKER
            for child in para:
                no_new_line = False    
                if(child.tag == "simplesect"):
                    for child_para in child:
                        if(child_para.tag == "title" and child_para.text):
                            retstr += self.make_para_title(child_para.text.strip(), 4)
                        elif(child_para.text):
                            retstr += "".ljust(4, " ") + "| " + child_para.text.strip() + LINE_BREAKER
                if(child.tag == "preformatted"):
                    retstr += "::" + LINE_BREAKER + LINE_BREAKER
                    if(child.text):
                        for line in child.text.splitlines():
                            retstr += "  " + line + LINE_BREAKER
                if(child.tag == "ref" and child.text):
                    retstr = retstr.rstrip('\n')
                    retstr += " " + self._build_ref(child)
                    no_new_line = True
                if(child.tag == "programlisting"):
                    retstr += self._build_code_block(child)
                if(child.tag == "itemizedlist"):
                    retstr += self._build_itemizedlist(child)
                if(child.tag == "verbatim"):
                    retstr += self._build_verbatim(child)
                if(not no_new_line):
                    retstr += LINE_BREAKER
                if(child.tail):
                    retstr += textwrap.fill(child.tail.strip(), MAX_COLUMN) + LINE_BREAKER + LINE_BREAKER
        return retstr
    
    def _find_text_ref(self, node):
        retstr = ""
        if(node.text):
            retstr += node.text.strip()
        for child in node:
            if(child.tag == "ref"):
                retstr += " " + self._build_ref(child) + " "
            if(child.tail):
                retstr += child.tail.strip()
        return retstr
    
    def _build_row_breaker(self, columns):
        retstr = "+"
        for column in columns:
            retstr += "".ljust(column, "-") + "+"
        return retstr + LINE_BREAKER
    
    def _wrap_cell(self, text, length = 30):
        newlines = []
        for line in text.splitlines():
            newlines.extend(textwrap.wrap(line, length))
        return newlines
        
    def _build_row(self, row, columns):
        retstr = ""
        row_lines = []
        max_line = 0
        for i in range(3):
            row_lines.append(row[i].splitlines())
            if(max_line < len(row_lines[i])):
                max_line = len(row_lines[i])
        
        for i in range(max_line):
            for j in range(3):
                retstr += "|"
                if(len(row_lines[j]) > i):
                    retstr += row_lines[j][i]
                    retstr += "".ljust(columns[j] - len(row_lines[j][i]), " ")
                else:
                    retstr += "".ljust(columns[j], " ")
            retstr += "|" + LINE_BREAKER
        return retstr
        
    def _build_table(self, rows):
        retstr = ""
        columns = [0, 0, 0]
        for row in rows:
            for i in range(3):
                for rowline in row[i].splitlines():
                    if(columns[i] < len(rowline) + 2):
                        columns[i] = len(rowline) + 2
                    
        #columns[0] = 40 if(columns[0] > 40) else columns[0]
        #columns[1] = 40 if(columns[1] > 40) else columns[1]
        #columns[2] = MAX_COLUMN - columns[0] - columns[1]
        
        retstr += self._build_row_breaker(columns)
        for row in rows:
            retstr += self._build_row(row, columns)
            retstr += self._build_row_breaker(columns)
        return retstr;
        
    def build_param_list(self, params, paramdescs):
        retstr = ""
        param_descriptions = []
        for desc in paramdescs:
            param_descriptions.append(desc)

        rows = []
        rows.append(("Name", "Type", "Descritpion"))
        for param in params:
            declname = param.findtext("declname")
            paramdesc = None
            for desc in param_descriptions:
                paramname = desc.findtext("parameternamelist/parametername")
                if(paramname.lower() == declname.lower()):
                    paramdesc = desc.find("parameterdescription")
                    break
            decltype = self._find_text_ref(param.find("type"))
            rows.append((declname, decltype, self.get_text(paramdesc)))
            
        if(len(rows) > 1):    
            retstr += self._build_table(rows)
        return retstr
     
    def _build_enum(self, member):
        enum_id = member.attrib["id"]
        file, tag = get_page(enum_id)
        retstr = self._build_title(member.findtext("name"), ref = tag)
        detail_node = self.get_desc_node(member)
        if(detail_node is not None):
            retstr += LINE_BREAKER
            retstr += self.get_text(detail_node) 
            
        rows = []
        rows.append(("Name", "Initializer", "Descritpion"))
        for enumvalue in member.iter("enumvalue"):
            name = enumvalue.findtext("name")
            initializer = enumvalue.findtext("initializer")
            if(not initializer):
                initializer = ""
            desc = self.get_text(enumvalue.find("briefdescription"))
            desc += self.get_text(enumvalue.find("detaileddescription"))
            if(not desc):
                desc = ""
            rows.append((name, initializer, desc))
        
        if(len(rows) > 1):    
            retstr += self._build_table(rows)
        return retstr
        
    
    def _build_struct(self, node):
        retstr = ""
        detail_node = self.get_desc_node(node)
        if(detail_node is not None):
            retstr += self.get_text(detail_node) + LINE_BREAKER
        rows = []
        rows.append(("Name", "Type", "Descritpion"))
        for member in node.iter("memberdef"):
            if(member.attrib["kind"] == "variable"):
                name = member.findtext("name")
                type = self._find_text_ref(member.find("type"))
                desc = self.get_text(member.find("briefdescription"))
                desc += self.get_text(member.find("detaileddescription"))
                desc += self.get_text(member.find("inbodydescription"))
                if(not desc):
                    desc = ""
                rows.append((name, type, desc))

        if(len(rows) > 1):    
            retstr += self._build_table(rows)
        return retstr
    
    def _build_class(self, node):
        retstr = ""
        
        for member in node.iter("memberdef"):
            if(member.attrib["kind"] == "function"):
                retstr += self.build_function(member)
        return retstr

    def get_desc_node(self, member):
        detail_node = member.find("detaileddescription")
        brief_node = member.find("briefdescription")
        detail_txt = ""
        if(detail_node == None and brief_node == None):
            return None
        
        if(detail_node is not None):
            detail_txt = detail_node.findtext("para")
            
        if(not detail_txt and brief_node != None):
            detail_txt = brief_node.findtext("para")
            detail_node = brief_node
            
        return detail_node
        
    def build_function(self, member):
        retstr = ""
        
        detail_node = self.get_desc_node(member)
        if(detail_node is None):
            return ""
        detail_txt = detail_node.findtext("para")
        if(not detail_txt or detail_txt.strip() == "{ignore}"):
            return ""
        
        func_id = member.attrib["id"]
        page_id, ref_id = get_page(func_id)
        retstr += self._build_title(member.findtext("name"), '-', ref = ref_id)
        retstr += self.get_text(detail_node)
        retstr += LINE_BREAKER
        retstr += self.build_param_list(member.iter("param"), detail_node.iter("parameteritem"))
        return retstr
    
    def _build_missed_types_and_structs(self):
        fout = open(os.path.join(self.output_dir, self.missing_filename), 'w+')
        fout.write(".. contents:: " + LINE_BREAKER)
        fout.write("    :local:"  + LINE_BREAKER)
        fout.write("    :depth: 2" + LINE_BREAKER + LINE_BREAKER)

        for key, value in self.missed_types_structs.iteritems():
            fout.write(self.covert_item(value[0], key, value[1]))
            #print(value)
            
        fout.write(self._build_page_ref_notes())
        
        fout.close()
            
    def _build_page_ref_notes(self):
        retstr = LINE_BREAKER
        #TODO
        for key, value in self.page_references.iteritems():
            page, tag = get_page(value[0])
            m = re.search("_8h_", page)
            if(m):
                continue;
            
            rstname = None
            if not page in self.references:
                self.missed_types_structs[value[0]] = (page, tag)
                rstname = os.path.splitext(self.missing_filename)[0]
            else:
                rstname = self.references[page][1]    
                #print(page)
            retstr += ".. _" + key + ": " + rstname + self.page_ext
            if(tag):
                retstr += "#" + self.anchor_prefix + "ref-" + tag
            retstr += LINE_BREAKER + LINE_BREAKER
        self.page_references = {}
        return retstr
    
    def _build_item_by_id(self, node, id):
        retstr = ""
        for member in node.iter("memberdef"):
            if(member.attrib["id"] != id):
                continue
            if(member.attrib["kind"] == "enum"):
                retstr += self._build_enum(member)
        return retstr
    
    def covert_item(self, compound, id, tag):
        xml_path = os.path.join(self.doxy_output_dir, "%s.xml" % compound)
        print("covert_item: id=%s, name=%s" % (id, xml_path))
        obj_root = etree.parse(xml_path).getroot()
        retstr = ""
        compound = obj_root.find("compounddef")
        compound_kind = compound.attrib["kind"]
        if(not tag):
            retstr += self._build_title(compound.findtext("compoundname"))
            if(compound_kind == "class"):
                retstr += self._build_class(compound)
            elif(compound_kind == "struct"):
                retstr += self._build_struct(compound)
        else:
            retstr += self._build_item_by_id(compound, id)
            
        return retstr
    
    def _build_page(self, compound):
        retstr = ""
        retstr += self.get_text(compound.find("detaileddescription"))
        return retstr
    
    def covert_doxy(self, type, name):
        ref_id = self.name_refid_map[name]
        xml_path = os.path.join(self.doxy_output_dir, "%s.xml" % ref_id)
        print("covert_doxy: type=%s, name=%s" % (type, xml_path))
        obj_root = etree.parse(xml_path).getroot()
        compound = obj_root.find("compounddef")
        compound_kind = compound.attrib["kind"]
        assert(type == compound_kind)
        retstr = ""
        if(compound_kind == "class"):
            retstr += self._build_class(compound)
        elif(compound_kind == "struct"):
            retstr += self._build_struct(compound)
        elif(compound_kind == "page"):
            retstr += self._build_page(compound)
        elif(compound_kind == "group"):
            retstr += self._build_page(compound)
        elif(compound_kind == "enum"):
            retstr += self._build_enum(compound)
        return retstr

        
if __name__ == '__main__':
    agent = DoxyGen2RST("doxygen", "wikipage", "TypesAndStructures.rest", is_github = True)
    agent.generate()