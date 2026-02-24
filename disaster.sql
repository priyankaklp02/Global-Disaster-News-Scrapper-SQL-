-- python and mysql projects
create database disaster_db;
use disaster_db;


CREATE TABLE disaster_news (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500),
    link TEXT,
    disaster_type VARCHAR(50),
    fetch_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE disaster_news
ADD COLUMN sentiment VARCHAR(20);

ALTER TABLE disaster_news 
ADD COLUMN date_scraped DATE;

SELECT * FROM disaster_news;
