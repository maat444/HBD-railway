export class Person3D {
    constructor(id = '', name = '', birthYear = '', comments = '') {
        this.id = id;
        this.name = name;
        this.birthYear = birthYear;
        this.comments = comments;
        this.children = [];
    }
}
