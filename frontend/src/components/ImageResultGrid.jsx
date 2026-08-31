import styled from "styled-components";


const ImageResultGrid = ({ images }) => {

    if (!images || images.length === 0) {
        return null;
    }


    return (
        <Container>

            <Header>
                <div>
                    <SectionLabel>
                        SEARCH RESULTS
                    </SectionLabel>

                    <Title>
                        검색된 이미지
                    </Title>
                </div>

                <Count>
                    {images.length} Images
                </Count>
            </Header>


            <Grid>

                {images.map((image, index) => (

                    <Card key={image.url}>

                        <ImageArea>

                            <Image
                                src={image.url}
                                alt={image.category}
                            />

                            <Number>
                                {String(index + 1).padStart(2, "0")}
                            </Number>

                        </ImageArea>


                        <Info>

                            <Category>
                                {image.category}
                            </Category>

                            <FileName>
                                {image.filename}
                            </FileName>

                        </Info>

                    </Card>

                ))}

            </Grid>

        </Container>
    );
};


export default ImageResultGrid;


/* ================================
   Styled Components
================================ */

const Container = styled.section`
    width: 100%;
    box-sizing: border-box;

    padding: 30px;

    background: #171a21;

    border: 1px solid #292e39;
    border-radius: 18px;

    box-shadow:
            0 12px 35px rgba(0, 0, 0, 0.2);
`;


const Header = styled.div`
    display: flex;

    justify-content: space-between;
    align-items: flex-end;

    margin-bottom: 24px;
`;


const SectionLabel = styled.div`
    margin-bottom: 8px;

    color: #818cf8;

    font-size: 11px;
    font-weight: 700;

    letter-spacing: 1.4px;
`;


const Title = styled.h2`
    margin: 0;

    color: #f8fafc;

    font-size: 24px;
    font-weight: 700;
`;


const Count = styled.div`
    padding: 7px 12px;

    background: #222634;

    border: 1px solid #303645;
    border-radius: 20px;

    color: #9ca3af;

    font-size: 12px;
    font-weight: 600;
`;


const Grid = styled.div`
    display: grid;

    grid-template-columns:
    repeat(auto-fill, minmax(220px, 1fr));

    gap: 18px;
`;


const Card = styled.div`
    overflow: hidden;

    background: #1e222c;

    border: 1px solid #2b303c;
    border-radius: 14px;

    transition:
            transform 0.2s ease,
            border-color 0.2s ease,
            box-shadow 0.2s ease;

    &:hover {
        transform: translateY(-4px);

        border-color: #4b5261;

        box-shadow:
                0 10px 25px rgba(0, 0, 0, 0.25);
    }
`;


const ImageArea = styled.div`
    position: relative;

    width: 100%;
    height: 210px;

    overflow: hidden;

    background: #11141a;
`;


const Image = styled.img`
  width: 100%;
  height: 100%;

  object-fit: cover;

  display: block;

  transition: transform 0.3s ease;

  ${Card}:hover & {
    transform: scale(1.035);
  }
`;


const Number = styled.div`
  position: absolute;

  top: 12px;
  right: 12px;

  min-width: 32px;
  height: 32px;

  display: flex;
  align-items: center;
  justify-content: center;

  padding: 0 8px;

  background: rgba(15, 17, 23, 0.78);

  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;

  color: #dbe2ea;

  font-size: 11px;
  font-weight: 700;

  backdrop-filter: blur(8px);
`;


const Info = styled.div`
  padding: 15px 16px 17px;
`;


const Category = styled.div`
  margin-bottom: 6px;

  color: #a5b4fc;

  font-size: 14px;
  font-weight: 700;
`;


const FileName = styled.div`
  color: #7f8795;

  font-size: 12px;

  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
`;