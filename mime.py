import re
import os
from pathlib import Path

directory = None

pattern_disagr = [
    [b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8"></head><body marginwidth="0" marginheight="0"></body></html>\r\n'],
    [b'@charset "utf-8";\n', b'\n', b'\r\n'],
    [b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8"></head><body></body></html>\r\n'],
    [b'<!DOCTYPE html><html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8"></head><body marginwidth="0" marginheight="0"></body></html>\r\n'],
]

def only_url(s):
    i = len(s) - 1
    while s[i] != "?" and i > -1: i-=1
    if i < 0 : return s
    return s[:i]
    
def split(s):
    for i in range(len(s)):
        if s[i] == ':': break
    return s[:i].strip(),s[i+1:].strip()

class BadMimeFile (Exception,BaseException):
    def __str__(self):
        return "The file is not a MimeFile. "

class MimeFile:
    proprietes = dict()
    childs = list()

    def __init__(self,mimefile,verb):
        self.verb = verb
        self.childs = list()
        mime_path = Path(mimefile)
        mime_path = mime_path.absolute()
        self.makedir(mime_path)

        if not mime_path.exists():
            error = f"File {mimefile} not found . \n (If the file exists, please rename the file. )"
            raise FileNotFoundError(error)
        elif not (mime_path.is_file()):
            error = f"{mimefile} is not a file."
            raise BadMimeFile(error)

        with open(mime_path,"rb") as f:
            data = f.readlines()

        try:
            d0 = (data[0].decode("utf-8")).lower()
        except Exception as E:
            error = f"{mime_path} is not a mime file."
            raise BadMimeFile(error)

        if (re.search(r": ",d0) == None) and ((re.search(r"from",d0) == None) or (re.search(r"to",d0) == None)):
            error = "The file is not a mime file."
            raise BadMimeFile

        i = 0
        while data[i] != b'\r\n' and data[i] != b'\n':
            i_dec = data[i].decode("utf-8")
            if i_dec[-1] == "\r\n" or  i_dec[-1] == "\n":
                i_dec = i_dec[:-1]

            if re.search(r":",i_dec) == None:
                value = i_dec.strip()
                self.proprietes[key] += value
            else:
                key,value = map(str.strip,split(i_dec))
                self.proprietes[key] = value

            i += 1

        i+=3

        section_content = list()
        section_properties = dict()

        if self.verb > 1: print('------Reading the MIME file.-------')
        prop = True
        while i < len(data) - 1:
            if (data[i] == b"\r\n" or data[i] == b"\n" ) and prop:
                prop = not prop
            else:
                if prop:
                    data_t = data[i].decode(encoding="utf-8")
                    
                    if data_t[-1] == "\r\n" or data_t[-1] == "\n":
                        data_t = (data_t)[:-1]
                    
                    data_t = data_t.strip()
                    key,value = map(str.strip,split(data_t))
                    section_properties[key] = value

                else:
                    try : 
                        dec_data = data[i].decode("utf-8")
                    except:
                        section_content.append(data[i])
                    else:
                        if re.search(r"MultipartBoundary",data[i].decode("utf-8")):
                            if not(section_content in pattern_disagr):
                                one_mime = MimePart(section_content,section_properties,i)
                                if self.verb > 1: print(one_mime,": riden. ")
                                self.childs.append(one_mime)
                            prop = not prop
                            section_content=list()
                            section_properties = dict()
                        else:
                            section_content.append(data[i])
            i+=1

        if section_content != [] and section_properties != dict():
            one_mime = MimePart(section_content,section_properties,i)
            if self.verb > 1: print(one_mime,": riden. ")
            self.childs.append(one_mime)
            prop = not prop
            section_content=list()
            section_properties = dict()

    def get(self,value):
        return self.proprietes.get(value)

    def iter_files(self):
        for i in self.childs:
            yield i

    def makedir(self,p):
        global directory
        rep = p.parent/p.stem
        rep = rep.absolute()
        rep = str(rep)
        if (rep[-1]=="." or rep[-1]=="/" or rep[-1]=="\\" ) :
            rep = rep[:-1] + "_"
        rep = Path(rep)
        try:
            os.mkdir(rep)
        except:
            bo = True
            rep1= rep
            n=1
            while bo:
                a=f'({n})'
                try:
                    os.mkdir(rep1)
                except : 
                    n+=1
                    rep1 = rep.parent / (rep.name+a)
                else:
                    bo = False
                    rep = rep1

        p=p.absolute()
        os.chdir(rep)
        directory = rep

    def extract_all(self):
        if self.verb > 1: print("-----------Extraction-------------")
        for i in self.childs:
            try:
                ch = self.childs[1:]
                ch.sort(key=lambda x: -len(x.get("Content-Type") if x.get("Content-Type") != None else 0 ))
                i.resolve_url(ch)
            except:
                continue
        
        all_set= set([x.get("Content-Type").split("/")[0] for x in self.childs])
        for x in all_set:
            if x == "text":
                continue
            try:
                os.mkdir('./'+x)
            except FileExistsError:
                continue

        for i in self.iter_files():
            if self.verb > 1: print(i,'---------->',i.location,': extracted. with url:',i.get("Content-Location"))
            i.extract()
        if self.verb > 0: print('\tSuccess ++ ')

class MimePart:
    def __init__(self,section_content,section_properties,id):
        self.proprietes = section_properties
        self.content = section_content
        self.id = id

    def __repr__(self):
        return f"MimePart({self.name})"

    def get(self,key):
        return self.proprietes.get(key)

    def resolve_url(self,childs_list):
        if (self.proprietes.get("Content-Type").split('/'))[0] != 'text' :
            raise TypeError("The current file is not a text file.")

        for i in range(len(self.content)):
            for j in childs_list:
                if j.get("Content-Location") == None: continue
                self.content[i] = (re.sub(re.escape(only_url(j.get("Content-Location").strip()))+r"(\?{1}[a-zA-Z0-9\-\&=;]{1,})?",j.location,(self.content[i]).decode(encoding="utf-8"))).encode(encoding="utf-8")

    def resolve_css(self,mimefilecss):
        with open(self.location, "r", encoding="utf-8") as f:
            data = f.read()

        for i in mimefilecss:
            data = re.sub(r"<[ ]?head[ ]?>",f'<head><link rel="stylesheet" href="{i.location}">',data)

        with open(self.location, "w", encoding="utf-8") as f:
            f.write(data)

        pass

    def extract(self):
        with open(self.location,"wb") as f:
            f.writelines(self.content)


    @property
    def name(self):
        p = self.get("Content-Location")
        extension = "."+self.get("Content-Type").split("/")[1]
        if extension == ".jpeg": extension = ".jpg"
        if p == None : return str(self.id) + extension
        p = Path(p)
        if extension==".svg+xml": extension = ".svg"
        invalid_char = [":","?",'"',"<",">","|","*"] 
        t = False
        for i in invalid_char:
            if p.name.find(i) >= 0:
                t = True
                break 

        if p.name == str(p) or t :
            return str(self.id)+extension
        return p.stem + extension


    @property
    def location(self):
        typ = self.get("Content-Type").split("/")[0]
        if typ == "text" :
            return "./"+self.name
        elif typ == "images":
            typ = "image"
        return "./"+typ+"/"+self.name