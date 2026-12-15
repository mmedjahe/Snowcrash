#include <unistd.h>
#include <fcntl.h>

int main(){
    int fd = open("/home/flag05/.flag", O_RDONLY);
    if (fd <0){
        close(fd);
        return 0;
    }
    char buf[4096];
    int i = 0;
    i = read(fd, buf, sizeof(buf));
    if ( i <= 0){
        close(fd);
        return 0;
    }
    buf[i] = '\0';
    int fdd = open("/tmp/metaverse.txt", O_CREAT | O_APPEND | O_WRONLY, 0644);
    if(fdd < 0){
        close(fd);
        return 0;
    }
    write(fdd, buf, i);
    close(fd);
    close(fdd);
}