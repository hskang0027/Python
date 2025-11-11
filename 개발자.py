#개발자 클래스를 정의: id, name, skills 속성을 가짐
class Developer:
    def __init__(self, id, name, skills):
        self.id = id
        self.name = name
        self.skills = skills

    def add_skill(self, skill):
        if skill not in self.skills:
            self.skills.append(skill)

    def remove_skill(self, skill):
        if skill in self.skills:
            self.skills.remove(skill)

    def __str__(self):
        #f-string:변수명을 직접 넘기는 문법
        return f"Developer(id={self.id}, name={self.name}, skills={self.skills})"
    
#인스턴스 생성
dev1 = Developer(1, "Alice", ["Python", "JavaScript"])
dev2 = Developer(2, "Bob", ["Java", "C++"])

#인스턴스 정보 출력
print(dev1)
print(dev2)

